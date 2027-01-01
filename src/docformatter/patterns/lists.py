#!/usr/bin/env python
#
#       docformatter.patterns.lists.py is part of the docformatter project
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
"""This module provides docformatter's list pattern recognition functions."""

# Standard Library Imports
import re
from re import Match
from typing import Iterator, List, Optional, Union

# docformatter Package Imports
from docformatter.constants import (
    BULLET_REGEX,
    CODE_FENCE_REGEX,
    ENUM_REGEX,
    GOOGLE_WRAPPABLE_SECTIONS,
    HEURISTIC_MIN_LIST_ASPECT_RATIO,
    LINE_BLOCK_REGEX,
    OPTION_REGEX,
    URL_REGEX,
)

# docformatter Local Imports
from .fields import (
    do_find_google_section_headers,
    is_epytext_field_list,
    is_field_list,
    is_google_field_list,
    is_numpy_field_list,
    is_sphinx_field_list,
    is_user_defined_field_list,
)
from .headers import is_alembic_header, is_numpy_section_header, is_rest_section_header
from .misc import is_grid_table, is_inline_math, is_literal_block, is_simple_table


def _create_multiline_windows(lines: list[str], window_size: int = 3) -> list[str]:
    r"""Create overlapping windows of consecutive lines.

    This allows pattern matching against multi-line constructs like
    NumPy section headers (e.g., "Parameters\\n----------") and reST
    section headers (e.g., "Title\\n=====").

    Parameters
    ----------
    lines : list[str]
        The list of individual lines.
    window_size : int
        Number of consecutive lines to join (default 3).

    Returns
    -------
    list[str]
        List of multi-line strings, each containing window_size consecutive
        lines joined with newlines.

    Notes
    -----
    Example:
        lines = ['A', 'B', 'C', 'D']
        _create_multiline_windows(lines, 2)
        # Returns: ['A\\nB', 'B\\nC', 'C\\nD']
    """
    if len(lines) < window_size:
        return ["\n".join(lines)] if lines else []

    return [
        "\n".join(lines[i : i + window_size])
        for i in range(len(lines) - window_size + 1)
    ]


def is_type_of_list(
    text: str,
    strict: bool,
    style: str,
    rest_sections: Optional[str] = None,
) -> bool:
    """Determine if docstring line is a list.

    Parameters
    ----------
    text : str
        The text to check for potential lists.
    strict : bool
        Whether to strictly adhere to the wrap length argument.  If True,
        even heuristic lists will be wrapped.
    style : str
        The docstring style in use.  One of 'epytext', 'sphinx', numpy', or 'googlw'.
    rest_sections : str, optional
        A regular expression used to find reST section header adornments.

    Returns
    -------
    bool
        True if a list pattern is identified, False otherwise.
    """
    split_lines = text.rstrip().splitlines()

    # Google Args/Returns entries look like NumPy "name : description" fields.
    # That would skip wrapping of the entire description.
    # When a Google section is present, leave wrapping to do_wrap_google_description.
    # NumPy style keeps the historical skip behaviour.
    _google_headers = do_find_google_section_headers(text)
    _has_wrappable_google = style != "numpy" and any(
        _name.lower() in GOOGLE_WRAPPABLE_SECTIONS for _, _, _name in _google_headers
    )

    if (
        not _has_wrappable_google and is_heuristic_list(text, strict)
    ) or has_code_fence(text, style):
        return True

    if is_field_list(text, style):
        return False

    if is_line_block(text) or is_block_quote(text):
        return True

    if _has_wrappable_google:
        return any(
            (
                is_bullet_list(line)
                or is_enumerated_list(line)
                or is_option_list(line)
                or is_grid_table(line)
                or is_literal_block(line)
                or is_simple_table(line)
                or is_inline_math(line)
                or is_alembic_header(line)
            )
            for line in split_lines
        )

    # Check for multi-line patterns (section headers) first.
    # These require looking at consecutive lines together.
    multiline_windows = _create_multiline_windows(split_lines, window_size=2)
    for window in multiline_windows:
        if is_rest_section_header(window, rest_sections) or is_numpy_section_header(
            window
        ):
            return True

    # Check single-line patterns.
    return any(
        (
            is_bullet_list(line)
            or is_enumerated_list(line)
            or is_option_list(line)
            or is_epytext_field_list(line)
            or is_sphinx_field_list(line)
            or is_numpy_field_list(line)
            or is_google_field_list(line)
            or is_user_defined_field_list(line)
            or is_grid_table(line)
            or is_literal_block(line)
            or is_simple_table(line)
            or is_inline_math(line)
            or is_alembic_header(line)
        )
        for line in split_lines
    )


def has_indented_lines(text: str) -> bool:
    """Check if the description has lines that are indented below another line.

    Parameters
    ----------
    text : str
        The description to check.  All lines need their indentation, so this can't be
        used for a summary, which starts right after the quotes.

    Returns
    -------
    bool
        True if a line is indented relative to the line above it, False otherwise.

    Notes
    -----
    In reST, these lines are a definition list:
        term
            The definition is indented and follows on the next line.

    Commands, code, and JSON often follow a sentence in the same way.  As for block
    quotes, only the text before the first field or Google section is checked, and links
    are wrapped on their own.

    See https://docutils.sourceforge.io/docs/user/rst/quickref.html#definition-lists
    """
    previous = ""
    for line in _get_lines_before_fields(text.expandtabs().splitlines()):
        if (
            line.strip()
            and previous.strip()
            and len(line) - len(line.lstrip()) > len(previous) - len(previous.lstrip())
            and not re.match(URL_REGEX, line.strip())
        ):
            return True
        previous = line

    return False


def _get_lines_before_fields(lines: List[str]) -> Iterator[str]:
    """Yield the lines before the first field or Google section."""
    for line in lines:
        stripped = line.strip()
        if (
            is_sphinx_field_list(stripped)
            or is_epytext_field_list(stripped)
            or do_find_google_section_headers(stripped)
        ):
            return
        yield line


def is_block_quote(text: str) -> bool:
    """Check if the text contains a block quote.

    Parameters
    ----------
    text : str
        The text to check for block quotes.

    Returns
    -------
    bool
        True if the text contains a block quote, False otherwise.

    Notes
    -----
    Block quotes are paragraphs that are indented relative to the rest of the text:
        Run both scripts.

            python first.py
            python second.py

    They are often used for commands, code, and simple tables.  Paragraphs in a field or
    a Google section are indented too, so only the text before the first one is checked.
    Links are wrapped on their own.

    See https://docutils.sourceforge.io/docs/user/rst/quickref.html#block-quotes
    """
    lines = text.expandtabs().splitlines()
    base_indent = min(
        (len(line) - len(line.lstrip()) for line in lines if line.strip()), default=0
    )

    previous = ""
    for line in _get_lines_before_fields(lines):
        stripped = line.strip()
        if (
            stripped
            and not previous
            and len(line) - len(line.lstrip()) > base_indent
            and not re.match(URL_REGEX, stripped)
        ):
            return True
        previous = stripped

    return False


def has_code_fence(text: str, style: str) -> bool:
    """Check if wrapping the text would join the lines of a Markdown code block.

    Parameters
    ----------
    text : str
        The text to check for code fences.
    style : str
        The docstring style in use.

    Returns
    -------
    bool
        True if the text contains a code fence, False otherwise.

    Notes
    -----
    Code blocks have the following pattern:
        ```python
        code
        ```

    Google sections are wrapped one by one, and those with a code block are left alone,
    so only the text before the first section is checked.
    """
    if not is_field_list(text, style):
        headers = do_find_google_section_headers(text)
        if headers:
            text = text[: headers[0][0]]

    return re.search(CODE_FENCE_REGEX, text, re.MULTILINE) is not None


def is_bullet_list(line: str) -> Union[Match[str], None]:
    """Check if the line is a bullet list item.

    Parameters
    ----------
    line : str
        The line to check for bullet list patterns.

    Returns
    -------
    Match[str] | None
        A match object if the line matches a bullet list pattern, None otherwise.

    Notes
    -----
    Bullet list items have the following pattern:
        - item
        * item
        + item
        • item

    See <https://docutils.sourceforge.io/docs/user/rst/quickref.html#bullet-lists>`_
    """
    return re.match(BULLET_REGEX, line)


def is_definition_list(line: str) -> Union[Match[str], None]:
    """Check if the line is a definition list item.

    Parameters
    ----------
    line : str
        The line to check for definition list patterns.

    Returns
    -------
    Match[str] | None
        A match object if the line matches a definition list pattern, None otherwise.

    Notes
    -----
    Definition list items have the following pattern:
        term: definition

    See <https://docutils.sourceforge.io/docs/user/rst/quickref.html#definition-lists>`_
    """
    return re.match(ENUM_REGEX, line)


def is_enumerated_list(line: str) -> Union[Match[str], None]:
    """Check if the line is an enumerated list item.

    Parameters
    ----------
    line : str
        The line to check for enumerated list patterns.

    Returns
    -------
    Match[str] | None
        A match object if the line matches an enumerated list pattern, None otherwise.

    Notes
    -----
    Enumerated list items have the following pattern:
        1. item
        2) item
        (3) item
        #. item

    See <https://docutils.sourceforge.io/docs/user/rst/quickref.html#enumerated-lists>`_
    """
    return re.match(ENUM_REGEX, line)


def is_heuristic_list(text: str, strict: bool) -> bool:
    """Check if the line is a heuristic list item.

    Heuristic lists are identified by a long number of lines with short columns.

    Parameters
    ----------
    text : str
        The text to check for heuristic list patterns.
    strict: bool
        If True, the function will return False.
        If False, it will return True if the text has a high aspect ratio,
        indicating it is likely a list.

    Returns
    -------
    Match[str] | None
        A match object if the line matches a heuristic list pattern, None otherwise.
    """
    split_lines = text.rstrip().splitlines()

    # TODO: Find a better way of doing this.  Conversely, create a logger and log
    #  potential lists for the user to decide if they are lists or not.
    # Very large number of lines but short columns probably means a list of
    # items.
    if (
        len(split_lines) / max([len(line.strip()) for line in split_lines] + [1])
        > HEURISTIC_MIN_LIST_ASPECT_RATIO
    ) and not strict:
        return True

    return False


def is_line_block(text: str) -> Union[Match[str], None]:
    """Check if the text contains a line block.

    Parameters
    ----------
    text : str
        The text to check for line block patterns.

    Returns
    -------
    Match[str] | None
        A match object if the text contains a line block, None otherwise.

    Notes
    -----
    Line blocks have the following pattern:
        | first line
        | second line

    A line block starts a new paragraph.  A line that starts with a vertical bar
    in the middle of a paragraph is ordinary text.

    See <https://docutils.sourceforge.io/docs/user/rst/quickref.html#line-blocks>`_
    """
    return re.search(LINE_BLOCK_REGEX, text)


def is_option_list(line: str) -> Union[Match[str], None]:
    """Check if the line is an option list item.

    Parameters
    ----------
    line : str
        The line to check for option list patterns.

    Returns
    -------
    Match[str] | None
        A match object if the line matches an option list pattern, None otherwise.

    Notes
    -----
    Option list items have the following pattern:
        -a, --all: Show all items.
        -h, --help: Show help message.

    See <https://docutils.sourceforge.io/docs/user/rst/quickref.html#option-lists>`_
    """
    return re.match(OPTION_REGEX, line)
