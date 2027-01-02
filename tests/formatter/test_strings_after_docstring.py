"""Format string statements that follow a docstring without losing tokens."""

# Standard Library Imports
import ast
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter


@pytest.mark.integration
@pytest.mark.requirement("docformatter_13.5")
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
@pytest.mark.parametrize("args", [[""], ["--black", ""]])
@pytest.mark.parametrize(
    "source, expected",
    [
        (
            'class A:\n\n    """a"""\n    """b"""\n    """c"""\n',
            'class A:\n    """a"""\n    """b"""\n    """c"""\n',
        ),
        (
            'def f():\n\n    """a"""\n    """b"""\n    """c"""\n',
            'def f():\n    """a"""\n    """b"""\n    """c"""\n',
        ),
        (
            'class A:\n\n    """a"""\n    """b"""\n    """c"""\n\n\nclass B:\n    pass\n',
            'class A:\n    """a"""\n    """b"""\n    """c"""\n\n\nclass B:\n    pass\n',
        ),
    ],
)
def test_strings_after_docstring(source, expected, newline, test_args, args):
    """Keep the indentation when two docstrings remove the same blank line."""
    source = source.replace("\n", newline)
    expected = expected.replace("\n", newline)
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    formatted = formatter._do_format_code(source)

    assert formatted == expected
    assert ast.dump(ast.parse(formatted)) == ast.dump(ast.parse(source))
    assert formatter._do_format_code(formatted) == formatted
