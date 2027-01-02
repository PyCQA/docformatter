"""Keep every line of a backslash continuation between two tokens."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter


@pytest.mark.integration
@pytest.mark.requirement("docformatter_13.2")
@pytest.mark.parametrize("args", [[""], ["--black", ""]])
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
@pytest.mark.parametrize(
    "source",
    [
        "value = 1 \\\n\\\n    + 2\n",
        "value = 1 \\\n\\\n\\\n    + 2\n",
        'value = f"""{name =\\\n\\\n}"""\n',
        'value = (\n    f"""{name =\\\n\\\n}""",\n)\n',
    ],
)
def test_continuation_lines_are_kept(source, newline, test_args, args):
    """A line that holds only a backslash must not be dropped."""
    source = source.replace("\n", newline)
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    formatted = formatter._do_format_code(source)

    assert formatted == source
    assert formatter._do_format_code(formatted) == formatted


@pytest.mark.integration
@pytest.mark.requirement("docformatter_13.2")
@pytest.mark.parametrize("args", [[""], ["--black", ""]])
@pytest.mark.parametrize(
    "source, expected",
    [
        (
            'class A:\n    """Doc."""\n    x = 1 \\\n\\\n        + 2\n',
            'class A:\n    """Doc."""\n\n    x = 1 \\\n\\\n        + 2\n',
        ),
        (
            'def f(name):\n    """Doc.\n    """\n    return f"{name =\\\n\\\n}"\n',
            'def f(name):\n    """Doc."""\n    return f"{name =\\\n\\\n}"\n',
        ),
    ],
)
def test_continuation_lines_after_docstring_rewrite(source, expected, test_args, args):
    """Keep the lines of a continuation when docstring formatting shifts the rows."""
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    formatted = formatter._do_format_code(source)

    assert formatted == expected
    assert formatter._do_format_code(formatted) == formatted
