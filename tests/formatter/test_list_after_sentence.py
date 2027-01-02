"""Keep a list apart from the sentence that introduces it."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter

ENUMERATED = "1. the name\n    2. the size"


def _source(text):
    return f'def f():\n    """{text}\n    """\n'


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2", "docformatter_10.1.1")
@pytest.mark.parametrize("args", [[""]])
@pytest.mark.parametrize("after", ["", "\n\n    More text."])
@pytest.mark.parametrize(
    "start, items",
    [
        ("Describe a file.", "- the name\n    - the size"),
        ("Describe a file.", "* the name\n    * the size"),
        ("Describe a file.", "1) the name\n    2) the size"),
        ("Describe a file.", ENUMERATED),
        ("Describe a\n    file.", ENUMERATED),
        ("Describe a file.", "1. the name"),
        ("Describe a\n    file.", "1. the name"),
    ],
)
def test_list_is_not_joined_to_a_moved_sentence(start, items, after, test_args, args):
    """A sentence moved from the summary ends before the list."""
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    rest = f"It consists of:\n    {items}{after}"
    formatted = formatter._do_format_code(_source(f"{start} {rest}"))

    assert formatted == _source(f"Describe a file.\n\n    {rest}")
    assert formatter._do_format_code(formatted) == formatted


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1")
@pytest.mark.parametrize("args", [[""]])
@pytest.mark.parametrize("second", ["1. the size", "1. the size\n    2. the type"])
def test_first_of_two_lists_is_not_joined(second, test_args, args):
    """The items above the sentence that introduces another list stay a list."""
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    rest = f"{ENUMERATED}\n    Then add:\n    {second}"

    assert formatter._do_format_code(
        _source(f"Describe a file.\n    {rest}")
    ) == _source(f"Describe a file.\n\n    {rest}")


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2.1")
@pytest.mark.parametrize("args", [[""]])
def test_number_of_an_item_does_not_end_the_summary(test_args, args):
    """An enumerated list after the summary is left alone."""
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    source = _source(f"Describe two things:\n    {ENUMERATED}\n\n    More text.")

    assert formatter._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1")
@pytest.mark.parametrize("args", [[""]])
def test_number_at_the_start_of_a_line_is_not_a_list(test_args, args):
    """A sentence with a number is joined like any other."""
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert formatter._do_format_code(
        _source("Wait. The default is\n    3.5 seconds.\n\n    More text.")
    ) == _source("Wait.\n\n    The default is 3.5 seconds.\n\n    More text.")
