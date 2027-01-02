# pylint: skip-file
# type: ignore
#
#       tests.formatter.test_do_format_code.py is part of the docformatter project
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
"""Module for testing the Formattor _do_format_code method."""

# Standard Library Imports
import contextlib
import sys

with contextlib.suppress(ImportError):
    if sys.version_info >= (3, 11):
        # Standard Library Imports
        import tomllib
    else:
        # Third Party Imports
        import tomli as tomllib

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter

NO_ARGS = [""]

with open("tests/_data/string_files/do_format_code.toml", "rb") as f:
    TEST_STRINGS = tomllib.load(f)


@pytest.mark.integration
@pytest.mark.parametrize(
    "test_key, args",
    [
        ("one_line", NO_ARGS),
        ("module_docstring", NO_ARGS),
        ("newline_module_variable", NO_ARGS),
        ("class_docstring", NO_ARGS),
        ("newline_class_variable", NO_ARGS),
        ("newline_outside_docstring", NO_ARGS),
        ("preserve_line_ending", NO_ARGS),
        ("non_docstring", NO_ARGS),
        ("tabbed_indentation", NO_ARGS),
        ("mixed_indentation", NO_ARGS),
        ("wrapped_indentation", NO_ARGS),
        ("preserve_whitespace", NO_ARGS),
        ("escaped_newlines", NO_ARGS),
        ("code_comments", NO_ARGS),
        ("inline_comment", NO_ARGS),
        ("raw_lowercase", NO_ARGS),
        ("raw_uppercase", NO_ARGS),
        ("raw_lowercase_single", NO_ARGS),
        ("raw_uppercase_single", NO_ARGS),
        ("unicode_lowercase", NO_ARGS),
        ("unicode_uppercase", NO_ARGS),
        ("unicode_lowercase_single", NO_ARGS),
        ("unicode_uppercase_single", NO_ARGS),
        ("nested_triple", NO_ARGS),
        ("multiple_sentences", NO_ARGS),
        ("multiple_sentences_same_line", NO_ARGS),
        ("multiline_summary", NO_ARGS),
        ("empty_lines", NO_ARGS),
        ("class_empty_lines", NO_ARGS),
        ("class_empty_lines_2", NO_ARGS),
        ("method_empty_lines", NO_ARGS),
        ("trailing_whitespace", NO_ARGS),
        ("parameter_list", NO_ARGS),
        ("single_quote", NO_ARGS),
        ("double_quote", NO_ARGS),
        ("nested_triple_quote", NO_ARGS),
        ("first_line_assignment", NO_ARGS),
        ("regular_strings", NO_ARGS),
        ("syntax_error", NO_ARGS),
        ("slash_r", NO_ARGS),
        ("slash_r_slash_n", NO_ARGS),
        ("strip_blank_lines", ["--black", ""]),
        ("range_miss", ["--range", "1", "1", ""]),
        ("range_hit", ["--range", "1", "2", ""]),
        ("length_ignore", ["--docstring-length", "1", "1", ""]),
        ("class_attribute_wrap", NO_ARGS),
        ("issue_51", NO_ARGS),
        ("issue_51_2", NO_ARGS),
        (
            "issue_79",
            NO_ARGS
            + [
                "--wrap-summaries",
                "100",
                "--wrap-descriptions",
                "100",
            ],
        ),
        ("issue_97", NO_ARGS),
        ("issue_97_2", NO_ARGS),
        ("issue_130", NO_ARGS),
        ("issue_139", NO_ARGS),
        ("issue_139_2", NO_ARGS),
        ("issue_156", NO_ARGS),
        ("issue_156_2", NO_ARGS),
        ("issue_156_173", NO_ARGS),
        ("issue_157_7", ["--wrap-descriptions", "88", ""]),
        ("issue_157_8", ["--wrap-descriptions", "88", ""]),
        ("issue_157_9", ["--wrap-descriptions", "88", ""]),
        ("issue_157_10", ["--wrap-descriptions", "88", ""]),
        ("issue_176", NO_ARGS),
        ("issue_176_black", NO_ARGS),
        ("issue_187", NO_ARGS),
        ("issue_203", NO_ARGS),
        ("issue_243", NO_ARGS),
        ("two_lines_between_stub_classes", NO_ARGS),
        ("two_lines_between_stub_classes_with_preceding_comment", NO_ARGS),
        ("ellipses_is_code_line", NO_ARGS),
        ("do_not_break_f_string_double_quotes", NO_ARGS),
        ("do_not_break_f_string_single_quotes", NO_ARGS),
        ("issue_331_black_module_docstring", ["--black", ""]),
        ("issue_351", NO_ARGS),
        ("issue_355", NO_ARGS),
        ("issue_360_no_trailing_newline", NO_ARGS),
        ("repeated_last_line_no_trailing_newline", NO_ARGS),
        ("repeated_closing_bracket_no_trailing_newline", NO_ARGS),
        ("repeated_blank_line_no_trailing_newline", NO_ARGS),
        ("issue_377_backslash_continuation", NO_ARGS),
        ("issue_377_module_docstring", NO_ARGS),
        ("issue_367", NO_ARGS),
        ("issue_366_triple_quote_in_parens_not_docstring", NO_ARGS),
        ("issue_343_return_raw_string", NO_ARGS),
        ("issue_343_call_argument", NO_ARGS),
        ("issue_315", NO_ARGS),
        ("summary_title_ends_with_double_quote", NO_ARGS),
        ("summary_sentence_ends_on_second_line", NO_ARGS),
        ("summary_split_keeps_indentation_before_doctest", NO_ARGS),
        ("module_docstring_after_blank_lines", NO_ARGS),
        ("two_lines_between_stub_functions", NO_ARGS),
    ],
)
def test_do_format_code(test_key, test_args, args):
    uut = Formatter(
        test_args,
        sys.stderr,
        sys.stdin,
        sys.stdout,
    )

    source = TEST_STRINGS[test_key]["source"]
    expected = TEST_STRINGS[test_key]["expected"]

    result = uut._do_format_code(source)
    assert result == expected, f"\nFailed {test_key}\nExpected {expected}\nGot {result}"


@pytest.mark.integration
@pytest.mark.requirement("PEP_257_5.3", "docformatter_5.1.2")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize("separator", ["", "    ", "\n"])
def test_do_format_code_preserves_summary_paragraphs(test_args, args, separator):
    """Preserve the paragraph boundary after splitting a multi-sentence summary."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    source = (
        "def foo():\n"
        '    """Summary. More detail.\n'
        f"{separator}\n"
        "    Another paragraph.\n"
        '    """\n'
    )
    expected = (
        "def foo():\n"
        '    """Summary.\n'
        "\n"
        "    More detail.\n"
        "\n"
        "    Another paragraph.\n"
        '    """\n'
    )

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == result


@pytest.mark.integration
@pytest.mark.requirement("docformatter_6.9")
@pytest.mark.parametrize("args", [NO_ARGS])
def test_do_format_code_inline_comment_after_docstring(test_args, args):
    """Docstring followed by an inline comment round-trips unchanged.

    See issue #347.  The source is inlined here rather than added to
    do_format_code.toml because the trailing comment is significant.
    """
    uut = Formatter(
        test_args,
        sys.stderr,
        sys.stdin,
        sys.stdout,
    )

    source = '"""This is a comment."""  # noqa: D415\n'

    assert uut._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_12.1.1")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize(
    "following",
    [
        "\n\ndef\tf():\n    pass\n",
        "\n\nclass\tB:\n    pass\n",
        "\n\n@dataclass\nclass B:\n    pass\n",
        "\n\nasync def f():\n    pass\n",
        "\n    @staticmethod\n    def f():\n        pass\n",
    ],
)
def test_attribute_docstring_before_decorated_or_async_definition(
    test_args, args, following
):
    """Only top-level definitions need two blank lines after an attribute."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    source = 'class A:\n    x = 1\n    """Value."""\n' + following

    assert uut._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_12.1")
@pytest.mark.parametrize("args", [NO_ARGS])
def test_annotated_attribute_docstrings(test_args, args):
    """Each annotated field has its own docstring, even without a default."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    source = (
        "class User:\n"
        '    """Account settings."""\n\n'
        "    name: str\n"
        '    """user name"""\n\n'
        "    aliases: list[\n        str\n    ]\n"
        '    """alternative names"""\n'
    )
    expected = source.replace("user name", "User name.").replace(
        "alternative names", "Alternative names."
    )

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_13.1")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize(
    "source",
    [
        'if enabled:\n    x: str\n"""unrelated"""\n',
        'class User:\n    """User."""\n\n    name: str\n"""unrelated"""\n',
        'x: int; print(42)\n"""unrelated"""\n',
    ],
)
def test_string_outside_attribute_statement(test_args, args, source):
    """A dedent or an intervening statement ends the field declaration."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert uut._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_12.1.1")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize("prefix_lines", [0, 12])
@pytest.mark.parametrize("blank_lines", [0, 1, 2, 3])
@pytest.mark.parametrize("definition", ["def f():\n    pass\n", "class C:\n    pass\n"])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_attribute_docstring_before_definition(
    test_args, args, prefix_lines, blank_lines, definition, newline
):
    """Keep two blank lines before definitions regardless of docstring position."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    prefix = "".join(f"_filler_{i} = {i}\n" for i in range(prefix_lines))
    attribute = prefix + 'x = 1\n"""Docstring."""\n'
    source = (attribute + "\n" * blank_lines + definition).replace("\n", newline)
    expected = (attribute + "\n\n" + definition).replace("\n", newline)

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == expected


@pytest.mark.integration
@pytest.mark.requirement("PEP_257_6.1", "PEP_257_9.5", "docformatter_13.3")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize("count", [1, 9])
@pytest.mark.parametrize(
    "block, formatted_block",
    [
        # The blank line after each function docstring is removed.
        (
            'def function_{i}():\n    """Return {i}."""\n\n    return {i}\n',
            'def function_{i}():\n    """Return {i}."""\n    return {i}\n',
        ),
        # A blank line is added after each class docstring.
        (
            'class Class_{i}:\n    """Class {i}."""\n    def method(self):\n'
            "        pass\n",
            'class Class_{i}:\n    """Class {i}."""\n\n    def method(self):\n'
            "        pass\n",
        ),
    ],
    ids=["function", "class"],
)
def test_blank_lines_kept_after_many_docstrings(
    test_args, args, count, block, formatted_block
):
    """Keep blank lines between definitions however many docstrings precede them.

    Changing the blank lines after a docstring shifts the position of every later token,
    which must not move the blank line removal onto other code.
    """
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    tail = (
        'def first():\n    """First."""\n    return 1\n\n\n'
        'def second():\n    """Second."""\n    return 2\n'
    )
    source = "".join(block.format(i=i) + "\n\n" for i in range(count)) + tail
    expected = (
        "".join(formatted_block.format(i=i) + "\n\n" for i in range(count)) + tail
    )

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_9.6")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize("indentation", ["  ", "    ", "\t"])
@pytest.mark.parametrize(
    "source",
    [
        'def outer():\n    """Outer."""\n\n    def inner():\n        return 1\n',
        'class Foo:\n    """Foo."""\n\n    def first(self):\n        """First."""\n\n'
        '    @property\n    def second(self):\n        """Second."""\n',
    ],
)
def test_nested_definition_blank_line_kept_any_indentation(
    test_args, args, source, indentation
):
    """Keep the blank line before a nested definition for any indentation."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    source = source.replace("    ", indentation)

    assert uut._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_9.6")
@pytest.mark.parametrize("args", [NO_ARGS, ["--blank", ""]])
@pytest.mark.parametrize(
    "source",
    [
        'def outer() -> None:\n    """Outer function."""\n\n'
        '    def inner() -> None:\n        """One-liner docstring."""\n\n'
        "    next_statement = 1\n",
        'def outer() -> None:\n    """Outer function."""\n\n'
        '    class Inner:\n        """One-liner class docstring."""\n\n'
        '    @some_decorator\n    class Another:\n        """Another class."""\n',
    ],
)
def test_nested_definition_blank_line_kept(test_args, args, source):
    """Keep the blank line after a nested definition with a one-line docstring."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert uut._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.requirement("PEP_257_9.5")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize("last_line", ["class body.", "def line.", "async def line."])
def test_docstring_text_is_not_a_nested_definition(test_args, args, last_line):
    """Add no blank line when the last docstring line only reads like a definition."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    source = (
        "def outer(token):\n"
        '    """Return the first token of the statement that directly follows the whole\n'
        f'    {last_line}"""\n'
        "    return token\n"
    )

    assert uut._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.3.1")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize("indentation", ["", "    "])
@pytest.mark.parametrize("target", [".. _a long link reference:", ".. _a.link:"])
def test_keep_long_hyperlink_target_together(test_args, args, indentation, target):
    """Preserve hyperlink targets (issue #269)."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    url = (
        "https://domain.invalid/with/a/really/very/long/path/that/exceeds/normal/width"
    )
    source = (
        ("def example():\n" if indentation else "")
        + f'{indentation}"""Example.\n\n'
        + f"{indentation}See the link reference for more information.\n\n"
        + f"{indentation}{target} {url}\n"
        + f'{indentation}"""\n'
    )

    result = uut._do_format_code(source)

    assert result == source
    assert uut._do_format_code(result) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1.3")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize("indentation", ["", "    "])
@pytest.mark.parametrize("summary", ["Summary.\n\n", ""])
@pytest.mark.parametrize(
    "url", ["", "\nhttps://example.com/a/very/long/link/that/must/not/be/wrapped"]
)
def test_preserve_click_no_wrap_paragraphs(test_args, args, indentation, summary, url):
    """Keep Click markers and their paragraph lines through full formatting."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    protected = "\\b\nThis is\na paragraph\nwithout rewrapping."
    protected += url
    body = summary + protected + "\n\nOrdinary text\ncontinues here."
    source = (
        ("def example():\n" if indentation else "")
        + indentation
        + '"""'
        + body.replace("\n", "\n" + indentation)
        + "\n"
        + indentation
        + '"""\n'
    )

    result = uut._do_format_code(source)

    assert protected.replace("\n", "\n" + indentation) in result
    assert "Ordinary text continues here." in result
    assert uut._do_format_code(result) == result


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2.1")
@pytest.mark.parametrize("args", [NO_ARGS])
def test_inline_literal_in_one_line_docstring(test_args, args):
    """Keep the directive inside the literal on a single line (issue #353)."""
    source = 'def f():\n    """Return the ``.. deprecated::`` block."""\n    pass\n'
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    formatted = formatter._do_format_code(source)
    assert formatted == source
    assert formatter._do_format_code(formatted) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_13.5")
@pytest.mark.parametrize("args", [NO_ARGS])
def test_format_docstring_with_spaced_equal_sign(test_args, args):
    """Format a docstring whose text has an equal sign with spaces around it."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    source = 'def f():\n    """return x = 1"""\n    return 1\n'

    assert uut._do_format_code(source) == (
        'def f():\n    """Return x = 1."""\n    return 1\n'
    )
