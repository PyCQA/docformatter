"""Tests that the lines of a reST line block are not joined."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter.configuration import Configurater
from docformatter.format import Formatter


def _format(source):
    """Format source with the default options."""
    configurater = Configurater(["docformatter", ""])
    configurater.do_parse_arguments()
    formatter = Formatter(configurater.args, sys.stderr, sys.stdin, sys.stdout)

    return formatter._do_format_code(source)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1.2")
@pytest.mark.parametrize(
    "lines",
    [
        "    | 221B Baker Street\n    | London\n",
        "    | 221B Baker Street\n    |\n    | London\n",
        "    | 221B Baker Street,\n      Marylebone\n    | London\n",
        "    | 221B Baker Street\n    | London\n\n    :param name: the person\n",
    ],
)
def test_line_block_is_not_joined(lines):
    """Each line of the block stays on its own line."""
    source = (
        "def address(name):\n"
        '    """Return the address.\n'
        "\n"
        "    Lines are kept as the sender wrote them.\n"
        "\n"
        f"{lines}"
        '    """\n'
    )

    assert _format(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1")
def test_vertical_bar_inside_paragraph_is_wrapped():
    """A line block cannot start in the middle of a paragraph."""
    source = (
        "def value():\n"
        '    """Return the value.\n'
        "\n"
        "    The value passed by the caller, an int\n"
        "    | None when not given.\n"
        '    """\n'
    )

    assert _format(source) == (
        "def value():\n"
        '    """Return the value.\n'
        "\n"
        "    The value passed by the caller, an int | None when not given.\n"
        '    """\n'
    )
