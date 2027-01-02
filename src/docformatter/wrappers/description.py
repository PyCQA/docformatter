#!/usr/bin/env python
#
#       docformatter.wrappers.description.py is part of the docformatter project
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
"""This module provides docformatter's description wrapper functions."""

# Standard Library Imports
import contextlib
import re
import textwrap
from typing import List

# docformatter Package Imports
import docformatter.patterns as _patterns
import docformatter.strings as _strings


def _wrap_description_lines(
    text: str, wrap_length: int, *, preserve_literal: bool
) -> str:
    """Wrap long lines independently while preserving paragraph separators."""
    blocks = []
    for block in re.split(r"(\n(?:[ \t]*\n)+)", text):
        first_line = block.partition("\n")[0].strip()
        if not block.strip() or (preserve_literal and first_line in (r"\b", "\b")):
            blocks.append(block)
            continue

        wrapped = []
        for line in block.split("\n"):
            if len(line) <= wrap_length:
                wrapped.append(line)
            else:
                indent = line[: len(line) - len(line.lstrip(" \t"))]
                wrapped.extend(_strings.description_to_list(line, indent, wrap_length))
        blocks.append("\n".join(wrapped))
    return "".join(blocks)


def do_wrap_description(  # noqa: PLR0913, PLR0917
    text,
    indentation,
    wrap_length,
    force_wrap,
    strict,
    rest_sections,
    style: str = "sphinx",
    *,
    preserve_line_breaks: bool = False,
    wrap_first_line: bool = False,
):
    """Return line-wrapped description text.

    We only wrap simple descriptions. We leave doctests, multi-paragraph text, and
    bulleted lists alone.

    Parameters
    ----------
    text : str
        The unwrapped description text.
    indentation : str
        The indentation string.
    wrap_length : int
        The line length at which to wrap long lines.
    force_wrap : bool
        Whether to force docformatter to wrap long lines when normally they
        would remain untouched.
    strict : bool
        Whether to strictly follow reST syntax to identify lists.
    rest_sections : str
        A regular expression used to find reST section header adornments.
    style : str
        The name of the docstring style to use when dealing with parameter
        lists (default is sphinx).
    preserve_line_breaks : bool
        Whether to wrap plain description lines independently.
    wrap_first_line : bool
        Whether to wrap the first line even if the rest is left alone.

    Returns
    -------
    str
        The description wrapped at wrap_length characters.
    """
    text = _strings.do_strip_leading_blank_lines(text)

    # TODO: Don't wrap the doctests, but wrap the remainder of the docstring.
    # Do not modify docstrings with doctests at all.
    if ">>>" in text:
        return text

    text = _strings.do_reindent(text, indentation).rstrip()

    # TODO: Don't wrap the code section or the lists, but wrap everything else.
    # Ignore possibly complicated cases.
    if wrap_length <= 0 or (
        not force_wrap
        and (
            _patterns.is_some_sort_of_code(text)
            or _patterns.do_find_rest_directives(text)
            or _patterns.is_type_of_list(text, strict, style, rest_sections)
            or _patterns.has_indented_lines(text)
            or _patterns.has_other_field_list(text, style)
        )
    ):
        if wrap_first_line and wrap_length > 0:
            _first, *_others = text.split("\n")
            _wrapped = textwrap.wrap(
                _first,
                width=wrap_length,
                subsequent_indent=indentation,
                break_long_words=False,
                break_on_hyphens=False,
            )
            return "\n".join([*_wrapped, *_others])
        return text

    if preserve_line_breaks and (
        force_wrap
        or not (
            _patterns.do_find_links(text)
            or _patterns.do_find_field_lists(text, style)[0]
            or _patterns.do_find_google_section_headers(text)
        )
    ):
        return _wrap_description_lines(
            text, wrap_length, preserve_literal=not force_wrap
        )

    # --force-wrap still unwraps everything as ordinary prose.
    # That includes lists and Google sections.
    # Structured Args/Returns wrapping is the default path below.
    if force_wrap:
        return (
            indentation
            + "\n".join(
                _strings.description_to_list(text, indentation, wrap_length)
            ).strip()
        )

    lines = _strings.do_split_description(text, indentation, wrap_length, style)

    return indentation + "\n".join(lines).strip()


def do_close_description(
    text: str,
    text_idx: int,
    indentation: str,
) -> List[str]:
    """Wrap any description following the last URL or field list.

    Parameters
    ----------
    text : str
        The docstring text.
    text_idx : int
        The index of the last URL or field list match.
    indentation : str
        The indentation string to use with docstrings.

    Returns
    -------
    _split_lines : list
        The text input split into individual lines.
    """
    _split_lines = []
    with contextlib.suppress(IndexError):
        _split_lines = (
            text[text_idx + 1 :] if text[text_idx] == "\n" else text[text_idx:]
        ).splitlines()
        for _idx, _line in enumerate(_split_lines):
            if _line not in ["", "\n", f"{indentation}"]:
                _split_lines[_idx] = f"{indentation}{_line.strip()}"

    return _split_lines
