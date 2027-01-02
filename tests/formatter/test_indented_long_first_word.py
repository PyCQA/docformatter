"""Module for testing that no text is lost after an indented long first word."""

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter
from docformatter.strings import do_wrap_text, use_textwrap_options


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
@pytest.mark.parametrize("args", [["--style", "google", ""]])
def test_text_after_an_indented_link_is_kept(test_args, args):
    """Keep the link and the text after it above a Google section."""
    source = '''def fetch(name):
    """Fetch a page.

    The names of the pages are listed in the reference:

        https://docs.example.com/en/latest/reference/connection_options.html
    Pages that do not exist are skipped.

    Args:
        name: The name of the page.
    """
'''
    expected = '''def fetch(name):
    """Fetch a page.

    The names of the pages are listed in the reference:

    https://docs.example.com/en/latest/reference/connection_options.html
    Pages that do not exist are skipped.

    Args:
        name: The name of the page.
    """
'''
    uut = Formatter(test_args, None, None, None)

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
@pytest.mark.parametrize("args", [["--force-wrap", ""]])
def test_text_after_an_indented_link_is_kept_with_force_wrap(test_args, args):
    """Keep the arguments that follow an indented link."""
    source = '''def connect(options):
    """Connect to the server.

    Args:
        options: The options for the connection. The names are in this list:

            https://docs.example.com/en/latest/reference/connection_options.html
        timeout: The number of seconds to wait for the server.
    """
'''
    uut = Formatter(test_args, None, None, None)

    result = uut._do_format_code(source)

    assert "".join(result.split()) == "".join(source.split())
    assert uut._do_format_code(result) == result


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.5")
@pytest.mark.parametrize("break_long_words", [True, False])
def test_do_wrap_text_keeps_all_words_after_dropped_spaces(break_long_words):
    """The first word only fits on the line without the spaces before it."""
    with use_textwrap_options(break_on_hyphens=True, break_long_words=break_long_words):
        assert do_wrap_text("    abcdefgh ij  klmnop q", 8, "", "") == [
            "abcdefgh",
            "ij",
            "klmnop q",
        ]


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.5")
def test_do_wrap_text_keeps_all_words_after_an_unbroken_long_word():
    """The first word doesn't fit on any line."""
    with use_textwrap_options(break_on_hyphens=True, break_long_words=False):
        assert do_wrap_text("  abcdefghijkl mn op", 8, "", "") == [
            "abcdefghijkl",
            "mn op",
        ]


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.5")
def test_do_wrap_text_keeps_leading_spaces_that_fit():
    """Leave the leading spaces alone if the first word fits after them."""
    assert do_wrap_text("  abcd ef  ghijkl", 8, "", "") == ["  abcd", "ef", "ghijkl"]


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.5")
def test_do_wrap_text_keeps_all_words_with_two_indents():
    """The indent of the first line and of the other lines have different lengths."""
    assert do_wrap_text("abc def  ghi jkl", 9, "", "  ") == [
        "abc def",
        "  ghi jkl",
    ]
