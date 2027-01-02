"""Tests that every reST list marker keeps a list from being wrapped."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter.configuration import Configurater
from docformatter.format import Formatter


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1")
@pytest.mark.parametrize(
    "markers",
    [
        ("•", "•"),
        ("‣", "‣"),
        ("⁃", "⁃"),
        ("1)", "2)"),
        ("(1)", "(2)"),
        ("#.", "#."),
        ("#)", "#)"),
        ("(#)", "(#)"),
    ],
)
def test_list_items_are_not_joined(markers):
    """Items stay on their own lines, as with ``-`` and ``1.`` markers."""
    first, second = markers
    source = (
        "def f():\n"
        '    """Load the settings.\n'
        "\n"
        "    Each file overrides the one before it.\n"
        "\n"
        f"    {first} the file in the home directory\n"
        f"    {second} the file in the project directory\n"
        '    """\n'
    )
    configurater = Configurater(["docformatter", ""])
    configurater.do_parse_arguments()
    formatter = Formatter(configurater.args, sys.stderr, sys.stdin, sys.stdout)

    assert formatter._do_format_code(source) == source
