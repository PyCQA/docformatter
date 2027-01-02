#!/usr/bin/env python
#
#       docformatter.strings.py is part of the docformatter project
#
# Copyright (C) 2012-2023 Steven Myint
# Copyright (C) 2023-2025 Doyle "weibullguy" Rowland
#
# Permission is hereby granted, free of charge, to any person obtaining
# a copy of this software and associated documentation files (the
# "Software"), to deal in the Software without restriction, including
# without limitation the rights to use, copy, modify, merge, publish,
# distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to
# the following conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS
# BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN
# ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
# CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
"""This module provides docformatter string manipulation functions."""

# Standard Library Imports
import contextlib
import contextvars
import re
import textwrap
from typing import Iterable, Iterator, List, Optional, Tuple, TypedDict, Union

# docformatter Package Imports
import docformatter.patterns as _patterns
import docformatter.util as _util
import docformatter.wrappers as _wrappers
from docformatter.constants import (
    ABBREVIATIONS,
    EPYTEXT_REGEX,
    GOOGLE_SECTION_REGEX,
    QUOTE_TYPES,
    RAW_QUOTE_TYPES,
    REST_FIELD_REGEX,
    SPHINX_REGEX,
    UCODE_QUOTE_TYPES,
)


class TextwrapOptions(TypedDict):
    """The textwrap options that docformatter lets the user set."""

    break_on_hyphens: bool
    break_long_words: bool


_TEXTWRAP_OPTIONS: contextvars.ContextVar[TextwrapOptions] = contextvars.ContextVar(
    "textwrap_options",
    default={"break_on_hyphens": True, "break_long_words": True},
)


def get_textwrap_options() -> TextwrapOptions:
    """Return the options passed to textwrap when wrapping docstring text.

    Returns
    -------
    dict
        The break_on_hyphens and break_long_words options for textwrap.
    """
    _options = _TEXTWRAP_OPTIONS.get()
    return {
        "break_on_hyphens": _options["break_on_hyphens"],
        "break_long_words": _options["break_long_words"],
    }


@contextlib.contextmanager
def use_textwrap_options(
    *, break_on_hyphens: bool, break_long_words: bool
) -> Iterator[None]:
    """Use the given textwrap options for all wrapping inside the block.

    Parameters
    ----------
    break_on_hyphens : bool
        Whether textwrap may break a line after a hyphen in a word.
    break_long_words : bool
        Whether textwrap may break a word longer than the wrap length.
    """
    _token = _TEXTWRAP_OPTIONS.set(
        {"break_on_hyphens": break_on_hyphens, "break_long_words": break_long_words}
    )
    try:
        yield
    finally:
        _TEXTWRAP_OPTIONS.reset(_token)


class LinkWrapper(textwrap.TextWrapper):
    """Wrap text without breaking the links in it, which would no longer work."""

    def _split(self, text: str) -> List[str]:
        _chunks: List[str] = []
        for _word in re.split("( +)", text):
            _chunks.extend([_word] if "://" in _word else super()._split(_word))
        return _chunks

    def _handle_long_word(
        self, reversed_chunks: List[str], cur_line: List[str], cur_len: int, width: int
    ) -> None:
        if "://" not in reversed_chunks[-1]:
            super()._handle_long_word(reversed_chunks, cur_line, cur_len, width)
        elif not cur_line:
            cur_line.append(reversed_chunks.pop())


def description_to_list(
    description: str,
    indentation: str,
    wrap_length: int,
) -> List[str]:
    """Convert the description to a list of wrap length lines.

    Parameters
    ----------
    description : str
        The docstring description.
    indentation : str
        The indentation (number of spaces or tabs) to place in front of each
        line.
    wrap_length : int
        The column to wrap each line at.

    Returns
    -------
    _wrapped_lines : list
          A list containing each line of the description wrapped at wrap_length.
    """
    # This is a description containing only one paragraph.
    if len(re.findall(r"\n\n", description)) <= 0:
        # textwrap.wrap turns a leading newline into a leading space on the
        # first wrapped line. Drop those newlines; they are only separators
        # left after a prior URL or field segment.
        return do_wrap_text(
            textwrap.dedent(description).lstrip("\n"),
            wrap_length,
            indentation,
            indentation,
        )

    # This is a description containing multiple paragraphs.
    _wrapped_lines = []
    for _line in description.split("\n\n"):
        # Splitting on blank lines can leave a newline at the start of a
        # paragraph that followed several of them; textwrap.wrap would turn
        # it into a leading space.
        _wrapped_line = do_wrap_text(
            textwrap.dedent(_line).lstrip("\n"),
            wrap_length,
            indentation,
            indentation,
        )

        if _wrapped_line:
            _wrapped_lines.extend(_wrapped_line)
        _wrapped_lines.append("")

        with contextlib.suppress(IndexError):
            if not _wrapped_lines[-1] and not _wrapped_lines[-2]:
                _wrapped_lines.pop(-1)

    if (
        description[-len(indentation) - 1 : -len(indentation)] == "\n"
        and description[-len(indentation) - 2 : -len(indentation)] != "\n\n"
    ):
        _wrapped_lines.pop(-1)

    return _wrapped_lines


def do_indent_rest_of_line(text: str, indentation: str) -> str:
    """Indent text that starts in the middle of a line like the lines below it.

    The text that follows a URL on the same line has no indentation, unlike the
    lines below it.  Without it ``textwrap.dedent`` leaves the indentation of
    those lines in place and wrapping turns it into extra spaces.

    Parameters
    ----------
    text : str
        The description text that starts right after a URL.
    indentation : str
        The indentation of the lines in the description.

    Returns
    -------
    text : str
        The text with the first line indented like the other ones.
    """
    _rest = text.lstrip(" \t")
    if _rest.startswith("\n"):
        return _rest

    return f"{indentation}{_rest}"


def do_clean_excess_whitespace(text: str, indentation: str) -> str:
    r"""Strip newlines and multiple whitespace from a string.

    This function deals with situations such as:

    `Get\n     Cookies.txt <https://chrome.google.com/webstore/detail/get-

    by returning:
    `Get Cookies.txt <https://chrome.google.com/webstore/detail/get-

    Parameters
    ----------
    text : str
        The text that needs to be processed.
    indentation : str
       The indentation pattern used.
    Returns
    -------
    text : str
       The text with internal newlines removed and excess whitespace removed.
    """
    _lines = text.splitlines()

    for _idx, _line in enumerate(_lines):
        if _idx > 0 and _line.strip():
            _lines[_idx] = f" {_line.strip()}"

    return f'{indentation}{"".join(list(_lines))}'


def do_find_shortest_indentation(lines: List[str]) -> str:
    """Determine the shortest indentation in a list of lines.

    Parameters
    ----------
    lines : list
        A list of lines to check indentation.

    Returns
    -------
    indentation : str
        The shortest (smallest number of spaces) indentation in the list of
        lines.
    """
    assert not isinstance(lines, str)

    indentation = None

    for line in lines:
        if line.strip():
            non_whitespace_index = len(line) - len(line.lstrip())
            _indent = line[:non_whitespace_index]
            if indentation is None or len(_indent) < len(indentation):
                indentation = _indent

    return indentation or ""


def do_normalize_line(line: str, newline: str) -> str:
    """Return line with fixed ending, if ending was present in line.

    Otherwise, does nothing.

    Parameters
    ----------
    line : str
        The line to normalize.
    newline : str
        The newline character to use for line endings.

    Returns
    -------
    normalized_line : str
        The supplied line with line endings replaced by the newline.
    """
    stripped = line.rstrip("\n\r")

    return stripped + newline if stripped != line else line


def do_normalize_line_endings(lines, newline):
    """Return fixed line endings.

    All lines will be modified to use the most common line ending.
    """
    return "".join([do_normalize_line(line, newline) for line in lines])


def do_normalize_summary(summary: str, noncap: Optional[List[str]] = None) -> str:
    """Return normalized docstring summary.

    A normalized docstring summary will have the first word capitalized and
    a period at the end.

    Parameters
    ----------
    summary : str
        The summary string.
    noncap : list
        A user-provided list of words not to capitalize when they appear as
        the first word in the summary.

    Returns
    -------
    summary : str
        The normalized summary string.
    """
    if noncap is None:
        noncap = []

    # Remove trailing whitespace
    summary = summary.rstrip()

    # Add period at end of sentence.  A title needs one only to separate a final
    # double quote from the closing quotes.
    if (
        summary
        and (summary[-1].isalnum() or summary[-1] in ['"', "'"])
        and (not summary.startswith("#") or summary[-1] == '"')
    ):
        summary += "."

    with contextlib.suppress(IndexError):
        # Look for underscores, periods in the first word, this would typically
        # indicate the first word is a variable name, file name, or some other
        # non-standard English word.  The search the list of user-defined
        # words not to capitalize.  If none of these exist capitalize the
        # first word of the summary.
        first_word = summary.split(" ", 1)[0]
        if first_word == summary and first_word.endswith("."):
            first_word = first_word[:-1]
        if (
            all(char not in first_word for char in ["_", "."])
            and first_word not in noncap
        ):
            summary = summary[0].upper() + summary[1:]

    return summary


def do_indent_moved_sentence(text: str, contents: str, indentation: str) -> str:
    """Return the description with a new indentation for its first line.

    Parameters
    ----------
    text : str
        The description.  Its first line was moved from the summary.
    contents : str
        The contents of the original docstring.
    indentation : str
        The indentation of the docstring.

    Returns
    -------
    str
        The description.  The first line is indented like the text of the docstring, and
        not like a list or a block quote that follows.
    """
    lines = contents.splitlines()[1:]
    indents = [line[: len(line) - len(line.lstrip())] for line in lines if line.strip()]
    if (
        not lines
        or not lines[0].strip()
        or text.lstrip().split("\n", 1)[0].rstrip().endswith(":")
    ):
        # The paragraph has only one line, or the lines below it can all be code, so
        # nothing else shows its indentation.
        indents.append(indentation)

    return min(indents, key=len) + text.lstrip()


def do_reindent(text, indentation):
    """Return reindented text that matches indentation."""
    if "\t" not in indentation:
        text = text.expandtabs()

    text = textwrap.dedent(text)

    return (
        "\n".join(
            [(indentation + line).rstrip() for line in text.splitlines()]
        ).rstrip()
        + "\n"
    )


def do_split_description(
    text: str,
    indentation: str,
    wrap_length: int,
    style: str,
) -> Union[List[str], Iterable]:
    """Split the description into a list of lines.

    Parameters
    ----------
    text : str
        The docstring description.
    indentation : str
        The indentation (number of spaces or tabs) to place in front of each
        line.
    wrap_length : int
        The column to wrap each line at.
    style : str
        The docstring style to use for dealing with parameter lists.

    Returns
    -------
    _lines : list
        A list containing each line of the description with any links put
        back together.
    """
    _lines: List[str] = []
    _text_idx = 0

    # Click uses a standalone backspace escape to keep a paragraph literal.
    # Protect these paragraphs before URL and field-list wrapping can join
    # their lines. Other paragraphs still use the regular wrapping rules.
    _paragraphs = re.split(r"\n(?:[ \t]*\n)+", text)
    _click_paragraphs = [
        _paragraph.split("\n", 1)[0].strip() in (r"\b", "\b")
        for _paragraph in _paragraphs
    ]
    if any(_click_paragraphs):
        for _paragraph, _is_click in zip(_paragraphs, _click_paragraphs):
            if _is_click:
                _lines.extend(_paragraph.splitlines())
            else:
                _lines.extend(
                    do_split_description(_paragraph, indentation, wrap_length, style)
                )
            _lines.append("")
        return _lines[:-1]

    # Check if the description contains any URLs.
    _url_idx = _patterns.do_find_links(text)

    # Check if the description contains any field lists.
    _field_idx, _wrap_fields = _patterns.do_find_field_lists(
        text,
        style,
    )

    # Field list wrapping takes precedence over URL wrapping.
    _url_idx = _util.prefer_field_over_url(
        _field_idx,
        _url_idx,
    )

    _google_headers = _patterns.do_find_google_section_headers(text)

    # Google Args/Returns sections are not Sphinx/Epytext field lists.
    # Wrap prose and each entry independently.
    # Do not treat the whole description as a list.
    if _google_headers and not (_field_idx and _wrap_fields):
        return _wrappers.do_wrap_google_description(
            text,
            indentation,
            wrap_length,
        )

    if not _url_idx and not (_field_idx and _wrap_fields):
        return description_to_list(
            text,
            indentation,
            wrap_length,
        )

    if _url_idx:
        _lines, _text_idx = _wrappers.do_wrap_urls(
            text,
            _url_idx,
            0,
            indentation,
            wrap_length,
        )

    if _field_idx:
        _lines, _text_idx = _wrappers.do_wrap_field_lists(
            text,
            _field_idx,
            _lines,
            _text_idx,
            indentation,
            wrap_length,
        )
    else:
        # Finally, add everything after the last URL or field list directive.
        _lines += _wrappers.do_close_description(text, _text_idx, indentation)

    return _lines


def _ends_with_ellipsis(text: str) -> bool:
    """Return True if text ends with an ellipsis rather than a sentence period."""
    return text.endswith(("...", "…"))


def do_split_first_sentence(text):
    """Split text into first sentence and the rest.

    Return a tuple (sentence, rest).
    """
    sentence = ""
    rest = text
    delimiter = ""
    previous_delimiter = ""
    in_inline_literal = False

    while rest:
        split = re.split(r"(\s)", rest, maxsplit=1)
        word = split[0]
        if len(split) == 3:  # noqa PLR2004
            delimiter = split[1]
            rest = split[2]
        else:
            assert len(split) == 1
            delimiter = ""
            rest = ""

        sentence += previous_delimiter + word
        if word.count("``") % 2:
            in_inline_literal = not in_inline_literal

        if (
            sentence.endswith(ABBREVIATIONS)
            or _ends_with_ellipsis(sentence)
            or in_inline_literal
        ):
            # Ignore punctuation in abbreviations, ellipses and inline literals.
            pass
        elif sentence.endswith((".", "?", "!")):
            break
        elif sentence.endswith(":") and delimiter == "\n":
            # Break on colon if it ends the line. This is a heuristic to detect
            # the beginning of some parameter list after wards.
            break

        previous_delimiter = delimiter
        delimiter = ""

    return sentence, delimiter + rest


def do_split_summary(lines, indentation: str = "") -> List[str]:
    """Split multi-sentence summary into the first sentence and the rest."""
    if not lines or not lines[0].strip():
        return lines

    text = lines[0].strip()

    tokens = re.split(r"(\s+)", text)  # Keep whitespace for accurate rejoining
    sentence = []
    i = 0

    while i < len(tokens):
        token = tokens[i]
        sentence.append(token)

        _so_far = "".join(sentence)

        # A period inside an unclosed inline literal (``...``) is part of the
        # literal, not the end of the sentence.
        _in_inline_literal = _so_far.count("``") % 2 == 1

        if (
            token.endswith(".")
            and not _ends_with_ellipsis(token)
            and not _in_inline_literal
            and not any(_so_far.strip().endswith(abbr) for abbr in ABBREVIATIONS)
        ):
            i += 1
            break

        i += 1

    rest = tokens[i:]
    first_sentence = "".join(sentence).strip()
    rest_text = "".join(rest).strip()

    lines[0] = first_sentence

    # If there is remaining text, it should become the beginning of the description
    # in a multiline docstring.  Thus, insert a newline and then the remaining text to
    # the list of lines.
    if rest_text:
        # A list can have a single item, and a doctest a single line, which is the last
        # line.
        _has_block = len(lines) > 1 and (
            _starts_numbered_item(lines[1]) or _starts_separate_block(lines[1])
        )
        _pos = 1 if _has_block or len(lines) >= 3 else 0  # noqa: PLR2004
        # An empty line has no indentation to copy, so use the next line with text.
        _indented = lines[_pos] or next(
            (line for line in lines[_pos + 1 :] if line.strip()), ""
        )
        _leading_spaces = _indented[: len(_indented) - len(_indented.lstrip())]
        _internal_spaces = " " * (_pos)
        lines.insert(1, "")
        if _pos and _starts_separate_block(lines[_pos + 1]):
            # Add the empty line that follows a summary with a single sentence, too.
            lines[_pos + 1 : _pos + 1] = [f"{_leading_spaces}{rest_text}", ""]
        elif _pos and (
            _patterns.is_bullet_list(lines[_pos + 1])
            or _starts_numbered_item(lines[_pos + 1])
            or (not lines[_pos + 1].strip() and lines[_pos + 2].strip())
            or _starts_indented_block(rest_text, lines[_pos + 1 :], indentation)
        ):
            # Do not replace the only separator before the next paragraph, and do not
            # join a list or code to the text before it.
            lines.insert(_pos + 1, f"{_leading_spaces}{rest_text}")
        else:
            lines[_pos + 1] = (
                f"{_leading_spaces}{rest_text}{_internal_spaces}"
                f"{lines[_pos + 1].strip()}"
            )
    elif _ends_summary_before_new_sentence(lines):
        lines.insert(1, "")

    return lines


def _get_indent_length(line) -> int:
    """Return the number of whitespace characters at the start of the line."""
    return len(line) - len(line.lstrip())


def _starts_indented_block(sentence, lines, indentation) -> bool:
    """Check if the first line below the sentence is indented, such as code.

    All lines can be code if the sentence ends with a colon.  Only the indentation of
    the docstring shows that they are indented.
    """
    indents = [_get_indent_length(line) for line in lines if line.strip()]
    if sentence.endswith(":"):
        indents.append(len(indentation))

    return _get_indent_length(lines[0]) > min(indents)


def _ends_summary_before_new_sentence(lines) -> bool:
    """Check if the first line is a sentence and the second one starts another.

    Only matters when a blank line follows later, since the summary would otherwise run
    up to that blank line.
    """
    return (
        len(lines) > 2  # noqa: PLR2004
        and any(not line.strip() for line in lines[2:])
        and lines[0].endswith(".")
        and not _ends_with_ellipsis(lines[0])
        and not lines[0].endswith(ABBREVIATIONS)
        and lines[0].count("``") % 2 == 0
        and lines[1].lstrip()[:1].isupper()
    )


def _continues_sentence(lines, index) -> bool:
    """Check if the line at index continues the sentence of the line before it.

    A list item, such as `name - description`, isn't a continuation.
    """
    _line = lines[index].strip()
    _previous = lines[index - 1].rstrip()

    return (
        _line[:1].islower()
        and not re.match(r"\S+\s*(--?|:|=)\s", _line)
        and not _patterns.is_probably_beginning_of_sentence(_line)
        and (
            not _previous.endswith((".", "?", "!", ":"))
            or _previous.endswith(ABBREVIATIONS)
        )
    )


def _starts_section_or_field(line) -> bool:
    """Check if the line is a Google section header or starts a field.

    A role at the start of a line, such as :class:`Foo`, isn't a field.
    """
    return bool(
        re.match(GOOGLE_SECTION_REGEX, line, re.IGNORECASE)
        or re.match(
            rf"\s*({REST_FIELD_REGEX}|{SPHINX_REGEX}|{EPYTEXT_REGEX})(?!`)", line
        )
    )


def _starts_separate_block(line) -> bool:
    """Check if the line starts a doctest, a Google section or a field."""
    return line.lstrip().startswith(">>>") or _starts_section_or_field(line)


def _starts_numbered_item(line) -> bool:
    """Check if the line is an item of an enumerated list, not only a number."""
    return bool(re.match(r"\s*\(?(\d{1,2}|#)[.)]\s", line))


def do_split_summary_and_description(contents, indentation: str = ""):
    """Split docstring into summary and description.

    Return tuple (summary, description).
    """
    split_lines = contents.rstrip().splitlines()
    split_lines = do_split_summary(split_lines, indentation)

    for index in range(1, len(split_lines)):
        # A doctest is never a part of the summary.
        if (
            not split_lines[index].lstrip().startswith(">>>")
            and index + 1 < len(split_lines)
            and _patterns.is_probably_beginning_of_sentence(split_lines[index + 1])
            and _continues_sentence(split_lines, index)
        ):
            # Splitting before this line would cut the sentence in two.
            if not re.match(r"\s*([-*]\s|@)", split_lines[index + 1]):
                # The symbol is a part of the text, e.g. `a * b`.
                continue
            if split_lines[index].rstrip().endswith((".", "?", "!", ":")):
                return (
                    "\n".join(split_lines[: index + 1]).strip(),
                    "\n".join(split_lines[index + 1 :]).rstrip(),
                )

        # Empty line separation would indicate the rest is the description or
        # symbol on second line probably is a description with a list.
        # A doctest, a Google section header (e.g. ``Args:``), a field
        # (e.g. ``:return:``) or an enumerated list after a colon also starts the
        # description.
        _is_blank = not split_lines[index].strip()
        _is_separate_block = _starts_separate_block(split_lines[index])
        # Only the first list does, as the lines above a second one aren't a summary.
        _is_numbered_list = (
            split_lines[index - 1].rstrip().endswith(":")
            and _starts_numbered_item(split_lines[index])
            and not any(_starts_numbered_item(line) for line in split_lines[:index])
        )
        if (
            _is_blank
            or _is_separate_block
            or _is_numbered_list
            or (
                index + 1 < len(split_lines)
                and _patterns.is_probably_beginning_of_sentence(split_lines[index + 1])
            )
        ):
            if index > 1 and (_is_blank or _is_separate_block or _is_numbered_list):
                # The summary spans several lines, so a sentence may end after the
                # first one.  Split it as if it were on one line, which is how the
                # next run would see it.  Lines that are indented below the others,
                # such as code, stay on their own if a sentence ends before them.
                _block = next(
                    (
                        _idx
                        for _idx in range(2, index)
                        if _get_indent_length(split_lines[_idx])
                        > _get_indent_length(split_lines[_idx - 1])
                    ),
                    index,
                )
                for _end in sorted({_block, index}):
                    _summary = " ".join(line.strip() for line in split_lines[:_end])
                    _lines = do_split_summary(
                        [_summary, *split_lines[_end:]], indentation
                    )
                    if _lines[0] != _summary:
                        return do_split_summary_and_description(
                            "\n".join(_lines), indentation
                        )
            return (
                "\n".join(split_lines[:index]).strip(),
                "\n".join(split_lines[index:]).rstrip(),
            )

    # Break on first sentence.
    split = do_split_first_sentence(contents)
    if split[0].strip() and split[1].strip():
        return (
            split[0].strip(),
            do_find_shortest_indentation(split[1].splitlines()[1:]) + split[1].strip(),
        )

    return contents, ""


def do_strip_docstring(docstring: str) -> Tuple[str, str]:
    """Return contents of docstring and opening quote type.

    Strips the docstring of its triple quotes, trailing white space,
    and line returns.  Determine the type of docstring quote (either string,
    raw, or Unicode) and returns the opening quotes, including the type
    identifier, with single quotes replaced by double quotes.

    Parameters
    ----------
    docstring: str
        The docstring, including the opening and closing triple quotes.

    Returns
    -------
    (docstring, open_quote) : tuple
        The docstring with the triple quotes removed.
        The opening quote type with single quotes replaced by double
        quotes.
    """
    docstring = docstring.strip()

    for quote in QUOTE_TYPES:
        if quote in RAW_QUOTE_TYPES + UCODE_QUOTE_TYPES and (
            docstring.startswith(quote) and docstring.endswith(quote[1:])
        ):
            return docstring.split(quote, 1)[1].rsplit(quote[1:], 1)[
                0
            ].strip(), quote.replace("'", '"')
        elif docstring.startswith(quote) and docstring.endswith(quote):
            return docstring.split(quote, 1)[1].rsplit(quote, 1)[
                0
            ].strip(), quote.replace("'", '"')

    raise ValueError(
        "docformatter only handles triple-quoted (single or double) strings"
    )


def do_strip_leading_blank_lines(text):
    """Return text with leading blank lines removed."""
    split = text.splitlines()

    found = next((index for index, line in enumerate(split) if line.strip()), 0)

    return "\n".join(split[found:])


def do_wrap_text(
    text: str,
    wrap_length: int,
    initial_indent: str,
    subsequent_indent: str,
) -> List[str]:
    """Wrap text so that wrapping the result again does not change it.

    A line break replaces the whole gap between two words. When that gap was wider
    than one space, the next word may fit on the line once the gap is a single
    space, so the text is wrapped again until the line breaks no longer move.

    Parameters
    ----------
    text : str
        The text to wrap.
    wrap_length : int
        The column to wrap each line at.
    initial_indent : str
        The indentation to place in front of the first line.
    subsequent_indent : str
        The indentation to place in front of all other lines.

    Returns
    -------
    _lines : list
        A list containing each line of the text wrapped at wrap_length.
    """
    _wrapper = LinkWrapper(
        width=wrap_length,
        initial_indent=initial_indent,
        subsequent_indent=subsequent_indent,
        **get_textwrap_options(),
    )
    text = re.sub(r"[\t\n\v\f\r]", " ", text.expandtabs()).rstrip(" ")

    while True:
        _lines = _wrapper.wrap(text)

        # Rebuild the text with a single space wherever a line break replaced a gap.
        # Words that were split at a hyphen have no gap and stay in one piece.
        _rest = text
        _narrowed = ""
        for _idx, _line in enumerate(_lines):
            _content = _line[len(subsequent_indent if _idx else initial_indent) :]
            # textwrap drops the leading spaces of the text if its first word does
            # not fit on the line after them.
            _rest = _rest[_rest.index(_content) + len(_content) :]
            _narrowed += _content
            if _rest.startswith(" "):
                _narrowed += " "
                _rest = _rest.lstrip(" ")

        if _narrowed == text:
            return _lines
        text = _narrowed
