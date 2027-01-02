"""Prose lines that start with adornment characters are not reST section headers."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.7.1")
@pytest.mark.parametrize("args", [[""]])
@pytest.mark.parametrize(
    "source, expected",
    [
        (
            "def f(*args):\n"
            '    """Forward the call.\n'
            "\n"
            "    The positional values are collected from the caller through the starred\n"  # noqa: E501
            "    *args parameter and forwarded unchanged to the wrapped function in the same order.\n"  # noqa: E501
            '    """\n',
            "def f(*args):\n"
            '    """Forward the call.\n'
            "\n"
            "    The positional values are collected from the caller through the\n"
            "    starred *args parameter and forwarded unchanged to the wrapped\n"
            "    function in the same order.\n"
            '    """\n',
        ),
        (
            "def f():\n"
            '    """Forward the call.\n'
            "\n"
            "    This keeps going and the sentence continues for quite a while until the\n"  # noqa: E501
            "    ... ellipsis starts the next line and then the text runs well past the limit.\n"  # noqa: E501
            '    """\n',
            "def f():\n"
            '    """Forward the call.\n'
            "\n"
            "    This keeps going and the sentence continues for quite a while until\n"
            "    the ... ellipsis starts the next line and then the text runs well\n"
            "    past the limit.\n"
            '    """\n',
        ),
    ],
)
def test_prose_line_starting_with_adornment_is_wrapped(
    source, expected, test_args, args
):
    """A prose line that starts with ``*`` or ``...`` is not a section underline."""
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    formatted = formatter._do_format_code(source)

    assert formatted == expected
    assert formatter._do_format_code(formatted) == formatted
