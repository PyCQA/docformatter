"""Tests for field bodies and other paragraphs that follow a blank line."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter.format import Formatter

NO_ARGS = [""]
EPYTEXT = ["--style", "epytext", ""]


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.4.2")
@pytest.mark.parametrize(
    "args, field, second_field",
    [(NO_ARGS, ":param x:", ":returns:"), (EPYTEXT, "@param x:", "@return:")],
)
def test_keep_field_body_after_blank_line(test_args, args, field, second_field):
    """An indented paragraph after a blank line is the body of the field."""
    source = f'''\
def f(x):
    """Do something.

    {field}

        The description of x.

    {second_field} something
    """
'''
    expected = f'''\
def f(x):
    """Do something.

    {field} The description of x.
    {second_field} something
    """
'''
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    assert uut._do_format_code(source) == expected
    assert uut._do_format_code(expected) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.4.2")
@pytest.mark.parametrize(
    "args, field, second_field",
    [(NO_ARGS, ":Example:", ":returns:"), (EPYTEXT, "@note:", "@return:")],
)
def test_keep_paragraphs_after_field(test_args, args, field, second_field):
    """Paragraphs that aren't indented don't belong to the field before them."""
    source = f'''\
def f(x):
    """Do something.

    {field}

    This paragraph follows a field without a body.

    {second_field} something

    This is the first paragraph after the fields.

        This is an indented paragraph.

    This is the last paragraph.
    """
'''
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    assert uut._do_format_code(source) == source
