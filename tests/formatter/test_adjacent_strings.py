"""Tests for strings that follow each other on the same line."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter.format import Formatter

NO_ARGS = [""]


@pytest.mark.integration
@pytest.mark.requirement("docformatter_13.2")
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize(
    "source",
    [
        'MESSAGE = "first " "second"\n',
        'MESSAGE = "first " f"second {name}" "third"\n',
        'MESSAGE = "first " \\\n    "second"\n',
    ],
)
def test_keep_space_between_strings(test_args, args, source):
    """The code between two strings is not changed."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    assert uut._do_format_code(source) == source
