#!/usr/bin/env python
#
#       docformatter.format.py is part of the docformatter project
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
"""This module provides docformatter's Formattor class."""

# Standard Library Imports
import argparse
import collections
import contextlib
import difflib
import io
import os
import tokenize
from typing import Any, TextIO, Union

# docformatter Package Imports
import docformatter.classify as _classify
import docformatter.encode as _encode
import docformatter.patterns as _patterns
import docformatter.strings as _strings
import docformatter.util as _util
import docformatter.wrappers as _wrappers
from docformatter.constants import QUOTE_TYPES

unicode = str


def _do_remove_preceding_blank_lines(
    tokens: list[tokenize.TokenInfo],
    blocks: list[tuple[int, int, str]],
) -> list[tokenize.TokenInfo]:
    """Remove all blank lines preceding a docstring.

    docformatter_6.8: No blank lines before a class docstring.
    docformatter_8.3: No blank lines before a module docstring.
    docformatter_8.3.1: One blank line before a module docstring if the docstring
    follows immediately after a shebang line.
    docformatter_9.9: No blank lines before a function or method docstring.
    docformatter_12.2: No blank lines before an attribute docstring.

    Parameters
    ----------
    tokens : list
        A list of tokens from the source code.
    blocks : list
        A list of tuples containing the index of any docstrings and the docstring type.

    Returns
    -------
    list
        A list of tokens with blank lines preceding docstrings removed.
    """
    _num_tokens = len(tokens)
    _indices_to_remove = []

    for i in range(_num_tokens):
        match = next(((s, d, t) for (s, d, t) in blocks if d == i), None)
        if match:
            s, d, typ = match
            for j in range(d - 1, 0, -1):
                # Break out of loop once we reach a class, function, method, or
                # attribute.  No more blank lines should be removed once we get to the
                # structure the docstring is associated with.
                if (
                    tokens[j].type == tokenize.NAME
                    and tokens[j].string in ("class", "def", "async")
                ) or (tokens[j].type == tokenize.OP and tokens[j].string in ("=", ":")):
                    break
                elif (
                    tokens[j].type in (tokenize.NEWLINE, tokenize.NL)
                    and tokens[j].line in ("\n", "\r\n")
                    and not tokens[j - 1].line.startswith("#")
                ):
                    _indices_to_remove.append(j)

    # We need to go in reverse order to prevent the token list indices from
    # getting out of whack.  For example, if _indices_to_remove = [5, 21] and we
    # removed index 5 first, then old index 22 would become the new index 21 and
    # the next iteration of the loop would remove the wrong token.  Two docstrings
    # can look back over the same blank line, so remove each index only once.
    _indices_to_remove = sorted(set(_indices_to_remove), reverse=True)

    # Loop through the token indices in reverse order and remove them from the token
    # line.
    for i in _indices_to_remove:
        tokens.pop(i)

    return tokens


def _do_skip_newlines(
    tokens: list[tokenize.TokenInfo],
    docstring_idx: int,
) -> int:
    """Skip newline tokens between anchor and docstring indices.

    Parameters
    ----------
    tokens : list
        The list of tokens representing the docstring text.
    docstring_idx : int
        The index in the list of tokens where the docstring begins.

    Returns
    -------
    int
        The index of the last newline token.
    """
    j = docstring_idx + 1
    while j < len(tokens) and tokens[j].type in (
        tokenize.NL,
        tokenize.NEWLINE,
    ):
        j += 1

    return j


def _do_count_following_blank_lines(
    tokens: list[tokenize.TokenInfo],
    docstring_idx: int,
    last_idx: int,
) -> int:
    """Count the blank lines that follow a docstring in the source.

    Parameters
    ----------
    tokens : list
        The tokenized Python source code.
    docstring_idx : int
        The index of the docstring token.
    last_idx : int
        The index of the first token after the newline tokens that follow the
        docstring.

    Returns
    -------
    int
        The number of blank lines between the docstring and the next token.
    """
    if tokens[docstring_idx + 1].type != tokenize.NEWLINE:
        return 0

    return sum(
        1 for _tok in tokens[docstring_idx + 2 : last_idx] if _tok.type == tokenize.NL
    )


def _is_multiline_parameter(tokens: list[tokenize.TokenInfo], index: int) -> bool:
    """Determine if a token is a multiline string parameter.

    A multiline string token spans multiple physical lines in the source code.
    This is determined by checking if the token's start and end line numbers
    are different.

    Parameters
    ----------
    tokens : list[tokenize.TokenInfo]
        The list of tokens.
    index : int
        The index of the token to check.

    Returns
    -------
    bool
        True if the token is a multiline string parameter, False otherwise.
    """
    if index >= len(tokens):
        return False

    token = tokens[index]
    return token.type == tokenize.STRING and token.start[0] != token.end[0]


def _do_update_token_indices(
    tokens: list[tokenize.TokenInfo],
) -> list[tokenize.TokenInfo]:
    """Update the indices of tokens after a newline that is to be removed.

    When a newline before a docstring is removed, the indices of all following tokens
    must be updated to reflect the missing newline.

    Parameters
    ----------
    tokens : list
        A list of tokens from the source code.

    Returns
    -------
    list
        The updated list of tokens.
    """
    _end_row = tokens[0].end[0]
    _end_col = tokens[0].end[1]
    _num_tokens = len(tokens)
    _prev_end_row = tokens[0].end[0]

    for i in range(1, _num_tokens):
        _num_rows, _num_cols = _get_num_rows_columns(tokens[i])

        # If the current token line is the same as the preceding token line,
        # the starting row for the current token should be the same as the ending
        # line for the previous token unless both lines are NEWLINES.
        # Also check if tokens are at the same position (handles multiline strings).
        # Compare against the previous token's row before it was shifted, since the
        # current token has not been shifted yet.
        is_multiline = _is_multiline_parameter(tokens, i - 1)
        is_same_line = tokens[i].line == tokens[i - 1].line
        is_same_position = tokens[i].start[0] == _prev_end_row
        # The rows from the previous token to this one, before either was shifted.
        _row_gap = tokens[i].start[0] - _prev_end_row
        _prev_end_row = tokens[i].end[0]
        # A backslash continuation between tokens joins two physical lines without
        # an NL token.  A multiline string can start on the previous token's row
        # and contain that backslash itself, so compare the original row positions
        # before treating it as a continuation between tokens.
        prev_line = tokens[i - 1].line.rstrip("\r\n")
        is_backslash_continuation = (
            not is_same_position and not is_same_line and prev_line.endswith("\\")
        )

        if not is_backslash_continuation and (
            is_multiline
            or (is_same_line or is_same_position)
            and tokens[i - 1].type
            not in (
                tokenize.NEWLINE,
                tokenize.NL,
            )
        ):
            _start_idx, _end_idx = _get_start_end_indices(
                tokens[i],
                tokens[i - 1],
                _num_rows,
                _num_cols,
            )

            tokens[i] = tokens[i]._replace(start=_start_idx)
            tokens[i] = tokens[i]._replace(end=_end_idx)
            if tokens[i].type in (tokenize.NEWLINE, tokenize.NL) and tokens[
                i - 1
            ].type in (tokenize.NEWLINE, tokenize.NL):
                tokens[i] = tokens[i]._replace(start=(_end_idx[0], tokens[i].start[1]))
        # If the current token line is different from the preceding token line,
        # the current token starting row should be one greater than the previous
        # token's end row.
        else:
            _start_idx, _end_idx = _get_unmatched_start_end_indices(
                tokens[i],
                tokens[i - 1],
                _num_rows,
            )
            # A continuation can go on over lines that hold only a backslash, so
            # keep every row of it instead of joining the two tokens' lines.
            if is_backslash_continuation and _row_gap > 1:
                _start_idx = (_start_idx[0] + _row_gap - 1, _start_idx[1])
                _end_idx = (_end_idx[0] + _row_gap - 1, _end_idx[1])

            tokens[i] = tokens[i]._replace(start=_start_idx)
            tokens[i] = tokens[i]._replace(end=_end_idx)

    return tokens


def _get_attribute_docstring_newlines(
    tokens: list[tokenize.TokenInfo],
    index: int,
) -> int:
    """Return number of newlines after an attribute docstring.

    docformatter_12.1: One blank line after an attribute docstring.
    docformatter_12.1.1: Two blank lines if followed by top-level class or function
                         definition.

    Parameters
    ----------
    tokens : list
        A list of tokens from the source code.
    index : int
        The index of the docstring token in the list of tokens.

    Returns
    -------
    newlines : int
        The number of newlines to insert after the docstring.
    """
    for i in range(index + 1, len(tokens)):
        token = tokens[i]
        if token.type in (tokenize.NL, tokenize.NEWLINE, tokenize.DEDENT):
            continue

        # A decorator on a method still belongs to the enclosing class.
        if token.start[1] != 0:
            break
        if token.type == tokenize.OP and token.string == "@":
            return 2
        if token.type == tokenize.NAME and token.string in ("class", "def", "async"):
            return 2
        break

    return 1


def _get_class_docstring_newlines(
    tokens: list[tokenize.TokenInfo],
    index: int,
) -> int:
    """Return number of newlines after a class docstring.

    PEP_257_6.1: One blank line after a class docstring.
    docformatter_6.9: Keep in-line comment after triple quotes in-line.

    Parameters
    ----------
    tokens : list
        A list of tokens from the source code.
    index : int
        The index of the docstring token in the list of tokens.

    Returns
    -------
    newlines : int
        The number of newlines to insert after the docstring.
    """
    j = index + 1
    indention_level = tokens[index].start[1]

    # The docstring is followed by a comment.
    if tokens[j].string.startswith("#"):
        return 0

    while j < len(tokens):
        if tokens[j].type in (tokenize.NL, tokenize.NEWLINE):
            j += 1
            continue

        if tokens[j].start[1] < indention_level:
            # Only top-level definitions get two blank lines.  A nested class
            # followed by a statement in the enclosing scope gets one.
            return 2 if tokens[j].start[1] == 0 else 1

        break

    return 1


def _get_function_docstring_newlines(  # noqa: PLR0911
    tokens: list[tokenize.TokenInfo],
    index: int,
) -> int:
    """Return number of newlines after a function or method docstring.

    PEP_257_9.5: No blank lines after a function or method docstring.
    docformatter_9.6: One blank line before a nested function or class definition.
    docformatter_9.7: Two blank lines after a function docstring if the stub function
    has no code.
    docformatter_9.8: One blank line after a method docstring if the stub method has
    no code.

    Parameters
    ----------
    tokens : list
        A list of tokens from the source code.
    index : int
        The index of the docstring token in the list of tokens.

    Returns
    -------
    newlines : int
        The number of newlines to insert after the docstring.
    """
    j = index + 1

    # The docstring is followed by a comment.
    if tokens[j].string.startswith("#"):
        return 0

    # Scan ahead to skip decorators and check for def/async def
    while j < len(tokens):
        if tokens[j].type == tokenize.OP and tokens[j].string == "@":
            # Skip to the end of the decorator line
            while j < len(tokens) and tokens[j][0] != tokenize.NEWLINE:
                j += 1
            j += 1
            continue

        # The docstring is followed by an attribute assignment.
        if tokens[j].type == tokenize.OP and tokens[j].string == "=":
            return 0

        # There is a line of code following the docstring.
        if _classify.is_code_line(tokens[j]):
            if tokens[j].start[1] == 0:
                return 1

            # The code belongs to the enclosing scope of a nested definition, so
            # the blank line is not inside this function's body.
            if tokens[j].start[1] < tokens[index].start[1]:
                return 1

            return 0

        # The docstring is followed by a nested function or class definition.
        if _classify.is_nested_definition_line(tokens[j]):
            return 1

        # There is a function or class definition following the docstring.
        if _classify.is_definition_line(tokens[j]):
            return 2

        j += 1

    return 0


def _get_module_docstring_newlines(
    tokens: list[tokenize.TokenInfo],
    index: int,
) -> int:
    """Return number of newlines after a module docstring.

    docformatter_8.2: One blank line after a module docstring.
    docformatter_8.4: Two blank lines after a module docstring if a top-level
    function or class definition follows it (PEP 8: top-level definitions are
    surrounded by two blank lines).

    Parameters
    ----------
    tokens : list
        A list of tokens from the source code.
    index : int
        The index of the docstring token in the list of tokens.

    Returns
    -------
    newlines : int
        The number of newlines to insert after the docstring.
    """
    j = index + 1

    while j < len(tokens):
        if tokens[j].type in (
            tokenize.NL,
            tokenize.NEWLINE,
            tokenize.INDENT,
            tokenize.DEDENT,
        ):
            j += 1
            continue

        # A decorated definition is still a definition; skip the decorator line.
        if tokens[j].type == tokenize.OP and tokens[j].string == "@":
            return 2

        if _classify.is_definition_line(tokens[j]):
            return 2

        break

    return 1


def _get_newlines_by_type(
    tokens: list[tokenize.TokenInfo],
    index: int,
) -> int:
    """Dispatch to the correct docstring formatter based on context.

    Returns the number of newlines to insert after the docstring.

    Parameters
    ----------
    tokens : list
        A list of tokens from the source code.
    index : int
        The index of the docstring token in the list of tokens.

    Returns
    -------
    int
        The number of newlines to insert after the docstring.
    """
    if _classify.is_docstring_at_end_of_file(tokens, index):
        # print("End of file")
        return 0
    elif _classify.is_module_docstring(tokens, index):
        # print("Module")
        return _get_module_docstring_newlines(tokens, index)
    elif _classify.is_class_docstring(tokens, index):
        # print("Class")
        return _get_class_docstring_newlines(tokens, index)
    elif _classify.is_function_or_method_docstring(tokens, index):
        # print("Function or method")
        return _get_function_docstring_newlines(tokens, index)
    elif _classify.is_attribute_docstring(tokens, index):
        # print("Attribute")
        return _get_attribute_docstring_newlines(tokens, index)

    return 0  # Default: probably a string literal


def _get_num_rows_columns(token: tokenize.TokenInfo) -> tuple[int, int]:
    """Determine the number of rows and columns needed for the docstring.

    Parameters
    ----------
    token : tokenize.TokenInfo
        The token whose rows and columns needs to be determined.

    Returns
    -------
    rows_cols : tuple(int, int)
        The number of rows and columns for the token.
    """
    # Find the number of rows and columns the line requires.  When the docstring is
    # multiple lines, we'll need to update the row in the end index appropriately.
    # The number of columns is needed to properly set the end index column number.
    _split_line = token.line.split("\n")
    _num_rows = len(_split_line) - 1
    _num_cols = len(_split_line[_num_rows - 1])

    return _num_rows, _num_cols


def _get_start_end_indices(
    token: tokenize.TokenInfo,
    prev_token: tokenize.TokenInfo,
    num_rows: int,
    num_cols: int,
) -> tuple[tuple[int, int], tuple[int, int]]:
    """Determine the start and end indices for the token.

    Parameters
    ----------
    token : tokenize.TokenInfo
        The token whose start and end indices are being determined.
    prev_token : tokenize.TokenInfo
        The token prior to the token whose start and end indices are being determined.
    num_rows : int
        The number of rows the token requires.
    num_cols : int
        The number of columns the token requires.

    Returns
    -------
    indices : tuple(tuple(int, int), tuple(int, int))
        The start and end index for the token.
    """
    _start_row = prev_token.end[0]
    _start_col = token.start[1]
    _end_row = _start_row
    _end_col = token.end[1]

    # For multiline STRING tokens, update the end row but keep the original end column.
    # The num_cols calculation from the line is incorrect for multiline strings because
    # the line attribute contains more than just the string content.
    if num_rows > 1 and token.type == tokenize.STRING:
        _end_row = _start_row + num_rows - 1
    elif num_rows > 1 and _end_row != prev_token.end[0]:
        _end_row = _start_row + num_rows - 1
        _end_col = num_cols

    return (_start_row, _start_col), (_end_row, _end_col)


def _get_unmatched_start_end_indices(
    token: tokenize.TokenInfo,
    prev_token: tokenize.TokenInfo,
    num_rows: int,
) -> tuple[tuple[int, int], tuple[int, int]]:
    """Determine the start and end indices for the token if it doesn't match the prior.

    Parameters
    ----------
    token : tokenize.TokenInfo
        The token whose start and end indices are being determined.
    prev_token : tokenize.TokenInfo
        The token prior to the token whose start and end indices are being determined.
    num_rows : int
        The number of rows the token requires.

    Returns
    -------
    indices : tuple(tuple(int, int), tuple(int, int))
        The start and end index for the token.
    """
    _start_row = prev_token.end[0] + 1
    _start_col = token.start[1]
    _end_row = _start_row
    _end_col = token.end[1]

    if any(
        [
            _classify.is_inline_comment(token),
            _classify.is_string_variable(token, prev_token),
            _classify.is_newline_continuation(token, prev_token),
            _classify.is_line_following_indent(token, prev_token),
            _classify.is_closing_quotes(token, prev_token),
            _classify.is_f_string(token, prev_token),
        ]
    ):
        _start_row = prev_token.end[0]

    if num_rows > 1 and token.type != tokenize.INDENT:
        _end_row = _end_row + num_rows - 1

    return (_start_row, _start_col), (_end_row, _end_col)


class _Untokenizer(tokenize.Untokenizer):
    __line = ""

    @property
    def prev_type(self):
        """Hide the type of the previous token.

        Python 3.12.3 to 3.12.9, 3.13.0 and 3.13.1 use it to add another space between
        two strings.
        """
        return None

    @prev_type.setter
    def prev_type(self, value):
        pass

    def untokenize(self, iterable):
        def _remember_line(tokens):
            for tok in tokens:
                self.__prev_line, self.__line = self.__line, tok[4]
                yield tok

        return super().untokenize(_remember_line(iterable))

    def add_backslash_continuation(self, start):
        """Add backslash continuations when rows increase without a newline token.

        This also inserts the correct amount of whitespace before the backslash.
        """
        row_offset = start[0] - self.prev_row
        if row_offset == 0:
            return

        newline = "\r\n" if self.__prev_line.endswith("\r\n") else "\n"
        line = self.__prev_line.rstrip("\\\r\n")
        ws = line[len(line.rstrip()) :]
        self.tokens.append(ws + f"\\{newline}" * row_offset)
        self.prev_col = 0

    def add_whitespace(self, start, line=""):
        row, col = start
        if row < self.prev_row or row == self.prev_row and col < self.prev_col:
            raise ValueError(
                "start ({},{}) precedes previous end ({},{})".format(
                    row, col, self.prev_row, self.prev_col
                )
            )
        self.add_backslash_continuation(start)
        col_offset = col - self.prev_col
        if col_offset:
            line = line or self.__line
            self.tokens.append(line[self.prev_col : col])


class FormatResult:
    """Possible exit codes."""

    ok = 0
    error = 1
    interrupted = 2
    format_required = 3


# noinspection PyArgumentList
class Formatter:
    """Format docstrings."""

    parser = None
    """Parser object."""

    args: argparse.Namespace = argparse.Namespace()

    def __init__(
        self,
        args: argparse.Namespace,
        stderror: TextIO,
        stdin: TextIO,
        stdout: TextIO,
    ) -> None:
        """Initialize a Formattor instance.

        Parameters
        ----------
        args : argparse.Namespace
            Any command line arguments passed during invocation or
            configuration file options.
        stderror : TextIO
            The standard error device.  Typically, the screen.
        stdin :  TextIO
            The standard input device.  Typically, the keyboard.
        stdout : TextIO
            The standard output device.  Typically, the screen.

        Returns
        -------
        object
        """
        self.args = args
        self.stderror: TextIO = stderror
        self.stdin: TextIO = stdin
        self.stdout: TextIO = stdout

        self.encodor = _encode.Encoder()

        self.new_tokens: list[tokenize.TokenInfo] = []

    def do_format_standard_in(
        self, parser: argparse.ArgumentParser
    ) -> Union[int, None]:
        """Check or format text from standard input.

        Parameters
        ----------
        parser : argparse.ArgumentParser
            The argument parser containing the formatting options.

        Returns
        -------
        int or None
            A FormatResult code when checking, or None after writing output.
        """
        if len(self.args.files) > 1:
            parser.error("cannot mix standard in and regular files")

        if self.args.in_place:
            parser.error("--in-place cannot be used with standard input")

        if self.args.recursive:
            parser.error("--recursive cannot be used with standard input")

        encoding = None
        stdout: Any = self.stdout  # its binary buffer takes bytes
        if isinstance(self.stdin, io.TextIOWrapper) and isinstance(
            stdout, io.TextIOWrapper
        ):
            # Like a file, the source may declare its own encoding.
            raw_source = self.stdin.buffer.read()
            try:
                encoding, _ = tokenize.detect_encoding(io.BytesIO(raw_source).readline)
            except SyntaxError:
                encoding = self.stdin.encoding
            # Keep a byte order mark in the text; it is handled below.
            encoding = "utf-8" if encoding == "utf-8-sig" else encoding
            source = raw_source.decode(encoding)
            stdout = stdout.buffer
        else:
            source = self.stdin.read()
        if not isinstance(source, unicode):
            encoding = self.stdin.encoding or self.encodor.system_encoding
            source = source.decode(encoding)

        # A byte order mark is not a token, so set it aside while formatting.
        bom = "\ufeff" if source.startswith("\ufeff") else ""
        formatted_source = bom + self._do_format_code(source[len(bom) :])

        if self.args.check:
            if source == formatted_source:
                return FormatResult.ok
            print("-", file=self.stderror)
            if self.args.diff:
                self._print_diff("-", source, formatted_source)
            return FormatResult.format_required

        stdout.write(
            formatted_source.encode(encoding) if encoding else formatted_source
        )
        return None

    def do_format_files(self) -> Union[int, None]:
        """Format multiple files.

        Return
        ------
        code : int | None
            One of the FormatResult return codes.
        """
        outcomes: dict[int, int] = collections.Counter()

        return_codes = [  # in order of preference
            FormatResult.error,
            FormatResult.format_required,
            FormatResult.ok,
        ]

        # Check explicit paths before discovery filters out non-Python inputs.
        sources = []
        for path in self.args.files:
            if os.path.exists(path):
                sources.append(path)
            elif path != "-":
                outcomes[FormatResult.error] += 1
                print(f"file not found: {path}", file=self.stderror)

        for filename in _util.find_py_files(
            sources, self.args.recursive, self.args.exclude
        ):
            try:
                result = self._do_format_file(filename)
                outcomes[result] += 1
            except OSError as exception:
                outcomes[FormatResult.error] += 1
                # noinspection PyTypeChecker
                print(unicode(exception), file=self.stderror)

        for code in return_codes:
            if outcomes[code]:
                return code

        return 0

    def _do_add_blank_lines(
        self,
        num_blank_lines: int,
        start_row: int,
        end_row: int,
    ) -> None:
        """Add the number of blank lines specified by num_blanks after the docstring.

        Parameters
        ----------
        num_blank_lines : int
            The number of blank lines to add.
        start_row : int
            The start index row for the first blank line.
        end_row : int
            The end index row for the first blank line.
        """
        _start = (start_row, 0)
        _end = (end_row, 1)
        for k in range(num_blank_lines):
            new_tok = tokenize.TokenInfo(
                type=tokenize.NEWLINE,
                string="\n",
                start=_start,
                end=_end,
                line="\n",
            )
            self.new_tokens.append(new_tok)
            _start = (_end[0] + 1, 0)
            _end = (_start[0], 1)

    def _do_add_formatted_docstring(
        self,
        token: tokenize.TokenInfo,
        next_token: tokenize.TokenInfo,
        docstring_type: str,
        blank_line_count: int,
    ) -> None:
        """Add a formatted docstring to the new tokens list.

        Parameters
        ----------
        token : tokenize.TokenInfo
            The token representing the docstring.
        next_token : tokenize.TokenInfo
            The next token after the docstring.
        docstring_type : str
            The type of the docstring (e.g., module, class, function, attribute).
        blank_line_count : int
            The number of blank lines to add after the docstring.
        """
        _indent = token.line[: token.start[1]] if docstring_type != "module" else ""
        _formatted = self._do_format_docstring(_indent, token.string)
        _line = _indent + _formatted

        # Add a newline to the end of the docstring line unless it already
        # has one or there is an in-line comment following it.
        if not _line.endswith("\n") and not next_token.string.startswith("#"):
            _line += "\n"

        # Add a token with the formatted docstring line.
        _new_tok = tokenize.TokenInfo(
            type=tokenize.STRING,
            string=_formatted,
            start=token.start,
            end=token.end,
            line=_line,
        )
        self.new_tokens.append(_new_tok)

        with contextlib.suppress(IndexError):
            if (
                self.new_tokens[-2].type == tokenize.INDENT
                and self.new_tokens[-2].end[0] == _new_tok.start[0]
            ):
                self.new_tokens[-2] = self.new_tokens[-2]._replace(line=_line)

        # If a comment follows the docstring, the comment and its own NEWLINE
        # token still have to be emitted, so skip adding a newline token and
        # any blank lines here; doing so would place them before the comment
        # and produce tokens whose positions move backwards.
        if next_token.string.startswith("#"):
            return

        _new_tok = tokenize.TokenInfo(
            type=tokenize.NEWLINE,
            string="\n",
            start=token.end,
            end=(token.end[0], token.end[1] + 1),
            line=_line,
        )
        self.new_tokens.append(_new_tok)

        # Add the appropriate number of NEWLINE tokens based on the type of
        # docstring.
        self._do_add_blank_lines(
            blank_line_count,
            _new_tok.end[0] + 1,
            _new_tok.end[0] + 1,
        )

    def _do_add_unformatted_docstring(
        self,
        token: tokenize.TokenInfo,
        docstring_type: str,
        blank_line_count: int = 0,
    ) -> None:
        """Add an unformatted docstring to the new tokens list.

        Parameters
        ----------
        token : tokenize.TokenInfo
            The token representing the docstring.
        docstring_type : str
            The type of the docstring (e.g., module, class, function, attribute).
        blank_line_count : int
            The number of blank lines that followed the docstring in the source,
            which are kept as-is because the docstring itself is left untouched.
        """
        _indent = token.line[: token.start[1]] if docstring_type != "module" else ""
        _line = _indent + token.string
        _new_token = tokenize.TokenInfo(
            type=tokenize.STRING,
            string=token.string,
            start=token.start,
            end=token.end,
            line=_line,
        )
        self.new_tokens.append(_new_token)

        # Add a token for the newline after the docstring.
        _new_token = tokenize.TokenInfo(
            type=tokenize.NEWLINE,
            string="\n",
            start=token.end,
            end=(token.end[0], token.end[1] + 1),
            line=_line,
        )
        self.new_tokens.append(_new_token)

        self._do_add_blank_lines(
            blank_line_count,
            _new_token.end[0] + 1,
            _new_token.end[0] + 1,
        )

    def _do_format_file(self, filename: str) -> int:
        """Format docstrings in a file.

        Parameters
        ----------
        filename : str
            The path to the file to be formatted.

        Return
        ------
        int
            One of the FormatResult codes.
        """
        self.encodor.do_detect_encoding(filename)

        with self.encodor.do_open_with_encoding(filename) as input_file:
            source = input_file.read()
            formatted_source = self._do_format_code(source)

        ret = FormatResult.ok
        show_diff = self.args.diff

        if source != formatted_source:
            ret = FormatResult.format_required
            if self.args.check:
                # noinspection PyTypeChecker
                print(unicode(filename), file=self.stderror)
            elif self.args.in_place:
                with self.encodor.do_open_with_encoding(
                    filename,
                    mode="w",
                ) as output_file:
                    output_file.write(formatted_source)
            else:
                show_diff = True

            if show_diff:
                self._print_diff(filename, source, formatted_source)

        return ret

    def _print_diff(self, filename: str, source: str, formatted_source: str) -> None:
        """Write a unified diff to standard output."""
        diff = difflib.unified_diff(
            source.splitlines(),
            formatted_source.splitlines(),
            f"before/{filename}",
            f"after/{filename}",
            lineterm="",
        )
        diff_text = "\n".join(list(diff) + [""])
        # Escape characters that the output encoding cannot represent.
        encoding = getattr(self.stdout, "encoding", None)
        if encoding:
            diff_text = diff_text.encode(encoding, errors="backslashreplace").decode(
                encoding
            )
        self.stdout.write(diff_text)

    def _do_format_code(self, source: str) -> str:
        """Return source code with docstrings formatted.

        Parameters
        ----------
        source : str
            The text from the source file.

        Returns
        -------
        str
            The source file text with docstrings formatted.
        """
        if not source:
            return source

        if self.args.line_range is not None:
            assert self.args.line_range[0] > 0 and self.args.line_range[1] > 0

        if self.args.length_range is not None:
            assert self.args.length_range[0] > 0 and self.args.length_range[1] > 0

        try:
            _original_newline = self.encodor.do_find_newline(source.splitlines(True))
            tokens = list(
                tokenize.generate_tokens(io.StringIO(source, newline="").readline)
            )

            # Perform docstring rewriting
            with _strings.use_textwrap_options(
                break_on_hyphens=getattr(self.args, "break_on_hyphens", True),
                break_long_words=getattr(self.args, "break_long_words", True),
            ):
                self._do_rewrite_docstring_blocks(tokens)
            _code = _Untokenizer().untokenize(self.new_tokens)

            return _strings.do_normalize_line_endings(
                _code.splitlines(True), _original_newline
            ).rstrip(" ")
        except (tokenize.TokenError, IndentationError):
            return source

    def _do_format_docstring(  # noqa PLR0911
        self,
        indentation: str,
        docstring: str,
    ) -> str:
        """Return formatted version of docstring.

        Parameters
        ----------
        indentation : str
            The indentation characters for the docstring.
        docstring : str
            The docstring itself.

        Returns
        -------
        str
            The docstring formatted according the various options.
        """
        contents, open_quote = _strings.do_strip_docstring(docstring)

        if (
            self.args.black
            and contents.startswith('"')
            or not self.args.black
            and self.args.pre_summary_space
        ):
            open_quote = f"{open_quote} "

        # Skip if there are nested triple double quotes
        if contents.count(QUOTE_TYPES[0]):
            return docstring

        # Do not modify things that start with doctests.
        if contents.lstrip().startswith(">>>"):
            return docstring

        # A leading Click no-wrap paragraph is literal content, not a
        # summary. Preserve it while still formatting subsequent prose.
        if not self.args.force_wrap and contents.split("\n", 1)[0].strip() in (
            r"\b",
            "\b",
        ):
            # Restore the first line indentation removed with the quotes.
            wrapped = _wrappers.do_wrap_description(
                indentation + contents,
                indentation=indentation,
                wrap_length=(
                    self.args.wrap_descriptions
                    - indentation.count("\t") * (self.args.tab_width - 1)
                ),
                force_wrap=False,
                strict=self.args.non_strict,
                rest_sections=self.args.rest_section_adorns,
                style=self.args.style,
                preserve_line_breaks=getattr(
                    self.args, "preserve_description_line_breaks", False
                ),
            ).lstrip()
            pre_summary = "\n" + indentation if self.args.pre_summary_newline else ""
            if self.args.pre_summary_newline:
                open_quote = open_quote.rstrip()
            post_description = "\n" if self.args.post_description_blank else ""
            return (
                f"{open_quote}{pre_summary}{wrapped}{post_description}\n"
                f'{indentation}"""'
            )

        # Do not modify docstring if the only thing it contains is a link.
        _links = _patterns.do_find_links(contents)
        with contextlib.suppress(IndexError):
            if _links[0][0] == 0 and _links[0][1] == len(contents):
                return docstring

        # Leave docstrings that start with a section header alone.  They have no
        # summary, and the section would lose its line breaks or its indentation.
        _lines = contents.splitlines()
        _header = "\n".join(_lines[:3])
        if not self.args.force_wrap and (
            _patterns.is_rest_section_header(_header, self.args.rest_section_adorns)
            or _patterns.is_numpy_section_header(_header)
            or _patterns.do_find_google_section_headers("".join(_lines[:1]))
        ):
            return docstring

        summary, description = _strings.do_split_summary_and_description(
            contents, indentation
        )

        # Leave docstrings with only field lists alone.
        if _patterns.is_field_list(
            summary,
            self.args.style,
        ):
            return docstring

        if not self.args.force_wrap and (
            _patterns.is_type_of_list(
                summary,
                # A wrapped summary can look like a list after the following
                # prose is removed. Keep the heuristic for single-line summaries.
                strict=self.args.non_strict
                or (
                    "\n" in summary and not _patterns.is_heuristic_list(contents, False)
                ),
                style=self.args.style,
                rest_sections=self.args.rest_section_adorns,
            )
            or _patterns.do_find_links(summary)
        ):
            # Something probably isn't right with the splitting.
            return docstring

        if description:
            _lines = [_line.rstrip() for _line in contents.splitlines()]
            _first_line = (
                _strings.do_strip_leading_blank_lines(description)
                .split("\n", 1)[0]
                .rstrip()
            )
            # The first line of a description that comes from the summary can have the
            # indentation of the code or list below it, even if its text didn't change.
            if _first_line not in _lines:
                description = _strings.do_indent_moved_sentence(
                    description, contents, indentation
                )
            # Sentences moved here from the summary are joined into one line.
            _is_moved = _first_line.strip() not in [_line.strip() for _line in _lines]
            return self._do_format_multiline_docstring(
                indentation,
                summary,
                description,
                open_quote,
                wrap_first_line=_is_moved,
            )

        return self._do_format_oneline_docstring(
            indentation,
            contents,
            open_quote,
        )

    def _do_format_oneline_docstring(
        self,
        indentation: str,
        contents: str,
        open_quote: str,
    ) -> str:
        """Format one line docstrings.

        Parameters
        ----------
        indentation : str
            The indentation to use for each line.
        contents : str
            The contents of the original docstring.
        open_quote : str
            The type of quote used by the original docstring.  Selected from
            QUOTE_TYPES.

        Returns
        -------
        str
            The formatted docstring.
        """
        # Keep tab compensation local to this docstring.
        wrap_length = self.args.wrap_summaries - indentation.count("\t") * (
            self.args.tab_width - 1
        )
        summary = _strings.do_normalize_summary(contents, self.args.non_cap)
        # A line that ends with a colon would be split from the rest on the next run.
        if self.args.make_summary_multi_line:
            beginning = f"{open_quote.rstrip()}\n{indentation}"
            ending = f'\n{indentation}"""'
            summary_wrapped = _wrappers.do_wrap_summary(
                summary,
                wrap_length=wrap_length,
                initial_indent=indentation,
                subsequent_indent=indentation,
                break_after_colon=False,
            ).strip()
            return f"{beginning}{summary_wrapped}{ending}"
        else:
            summary_wrapped = _wrappers.do_wrap_summary(
                open_quote + summary + '"""',
                wrap_length=wrap_length,
                initial_indent=indentation,
                subsequent_indent=indentation,
                break_after_colon=False,
            ).strip()
            if not (
                summary_wrapped.startswith(open_quote.rstrip())
                and summary_wrapped.endswith('"""')
            ):
                # textwrap can split a triple quote as part of a long word.
                # Keep both delimiters outside the text it can break.
                summary_wrapped = _wrappers.do_wrap_summary(
                    summary,
                    wrap_length=wrap_length,
                    initial_indent=indentation + " " * len(open_quote),
                    subsequent_indent=indentation,
                    break_after_colon=False,
                )
                return f'{open_quote}{summary_wrapped}\n{indentation}"""'
            if self.args.close_quotes_on_newline and "\n" in summary_wrapped:
                summary_wrapped = (
                    f"{summary_wrapped[:-3]}\n{indentation}{summary_wrapped[-3:]}"
                )
            return summary_wrapped

    def _do_format_multiline_docstring(
        self,
        indentation: str,
        summary: str,
        description: str,
        open_quote: str,
        *,
        wrap_first_line: bool = False,
    ) -> str:
        """Format multiline docstrings.

        Parameters
        ----------
        indentation : str
            The indentation to use for each line.
        summary : str
            The summary from the original docstring.
        description : str
            The long description from the original docstring.
        open_quote : str
            The type of quote used by the original docstring.  Selected from
            QUOTE_TYPES.
        wrap_first_line : bool
            Whether to wrap the first line of the description even if the rest of
            it isn't wrapped.

        Returns
        -------
        str
            The formatted docstring.
        """
        tab_compensation = indentation.count("\t") * (self.args.tab_width - 1)
        # Compensate for triple quotes by temporarily prepending 3 spaces.
        # This temporary prepending is undone below.
        initial_indent = (
            indentation if self.args.pre_summary_newline else 3 * " " + indentation
        )
        pre_summary = "\n" + indentation if self.args.pre_summary_newline else ""
        if self.args.pre_summary_newline:
            # Avoid trailing whitespace when a newline immediately follows open_quote.
            open_quote = open_quote.rstrip()
        summary = _wrappers.do_wrap_summary(
            _strings.do_normalize_summary(summary, self.args.non_cap),
            wrap_length=self.args.wrap_summaries - tab_compensation,
            initial_indent=initial_indent,
            subsequent_indent=indentation,
        ).lstrip()
        description = _wrappers.do_wrap_description(
            description,
            indentation=indentation,
            wrap_length=self.args.wrap_descriptions - tab_compensation,
            force_wrap=self.args.force_wrap,
            strict=self.args.non_strict,
            rest_sections=self.args.rest_section_adorns,
            style=self.args.style,
            preserve_line_breaks=getattr(
                self.args, "preserve_description_line_breaks", False
            ),
            wrap_first_line=wrap_first_line,
        )
        post_description = "\n" if self.args.post_description_blank else ""
        return f'''\
{open_quote}{pre_summary}{summary}

{description}{post_description}
{indentation}"""\
'''

    def _do_rewrite_docstring_blocks(
        self,
        tokens: list[tokenize.TokenInfo],
    ) -> None:
        """Replace all docstring blocks with properly formatted docstrings.

        Parameters
        ----------
        tokens : list
            The tokenized Python source code.
        """
        # print(tokens)
        _blocks = _classify.do_find_docstring_blocks(tokens)
        if getattr(self.args, "preserve_module_docstrings", False):
            _blocks = [block for block in _blocks if block[2] != "module"]
        _new_blocks: list[tuple[int, int, str]] = []
        _skip_indices: set[int] = set()
        self.new_tokens = []

        for _idx, _token in enumerate(tokens):
            if _idx in _skip_indices:
                continue

            _match = next(((s, d, t) for (s, d, t) in _blocks if d == _idx), None)
            if _match:
                _anchor_idx, _docstr_idx, _type = _match
                _last_idx = _do_skip_newlines(tokens, _docstr_idx)
                _skip_indices.update(range(_anchor_idx + 1, _last_idx))

                _docstring_token = tokens[_docstr_idx]
                _blank_line_count = _get_newlines_by_type(
                    tokens,
                    _docstr_idx,
                )

                if (
                    _util.is_in_range(
                        self.args.line_range,
                        _docstring_token.start[0],
                        _docstring_token.end[0],
                    )
                    and _util.has_correct_length(
                        self.args.length_range,
                        _docstring_token.start[0],
                        _docstring_token.end[0],
                    )
                    and not _patterns.is_string_constant(tokens[_docstr_idx - 1])
                ):
                    # Remove preceding blank lines only for selected docstrings.
                    # Earlier edits may have shifted their output token indices.
                    _new_blocks.append((_anchor_idx, len(self.new_tokens), _type))
                    self._do_add_formatted_docstring(
                        _docstring_token,
                        tokens[_idx + 1],
                        _type,
                        _blank_line_count,
                    )
                else:
                    self._do_add_unformatted_docstring(
                        _docstring_token,
                        _type,
                        _do_count_following_blank_lines(tokens, _docstr_idx, _last_idx),
                    )

                if (
                    (
                        len(self.new_tokens) > 1
                        and self.new_tokens[-2].string == tokens[_idx + 1].string
                        and _docstring_token.line == tokens[_idx + 1].line
                    )
                    or tokens[_idx + 1].string == "\n"
                    or tokens[_idx + 1].type in (tokenize.NEWLINE, tokenize.NL)
                ):
                    _skip_indices.add(_idx + 1)
                    continue
            else:
                _new_tok = _token
                # If it's a standalone STRING (not identified as a docstring block),
                # ensure .line ends with newline
                if _token.type == tokenize.STRING:
                    _line = _token.line
                    if not _line.endswith("\n"):
                        _line += "\n"
                    _new_tok = tokenize.TokenInfo(
                        type=_token.type,
                        string=_token.string,
                        start=_token.start,
                        end=_token.end,
                        line=_line,
                    )

                self.new_tokens.append(_new_tok)

        self.new_tokens = _do_remove_preceding_blank_lines(self.new_tokens, _new_blocks)
        self.new_tokens = _do_update_token_indices(self.new_tokens)
