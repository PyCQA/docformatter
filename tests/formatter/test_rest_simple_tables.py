"""Keep the rows of reST simple tables."""

import io

import pytest

from docformatter import Configurater, Formatter

TABLE = (
    "    =====  =====  ======\n"
    "    Input  Input  Output\n"
    "    A      B      A or B\n"
    "    =====  =====  ======\n"
    "    False  False  False\n"
    "    True   False  True\n"
    "    =====  =====  ======\n"
)


def _format(source, style):
    configuration = Configurater(["docformatter", "--style", style, "-"])
    configuration.do_parse_arguments()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )
    return formatter._do_format_code(source)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1.2")
@pytest.mark.parametrize("style", ["sphinx", "numpy", "google", "epytext"])
@pytest.mark.parametrize(
    "table",
    [
        TABLE,
        "    The table shows the values.\n\n" + TABLE,
        "    ==== =====\n    a    1.5\n    b    2.5\n    ==== =====\n",
    ],
)
@pytest.mark.parametrize(
    "after",
    ["", "\n    Args:\n        name: The name.\n", "\n    :param name: The name.\n"],
)
def test_simple_table_is_not_wrapped(table, after, style):
    """The rows of a table are not joined."""
    source = f'def f(name):\n    """Return the value.\n\n{table}{after}    """\n'
    assert _format(source, style) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1")
@pytest.mark.parametrize("text", ["a == b", "== and ===", "=== a ==="])
def test_text_with_equal_signs_is_wrapped(text):
    """Equal signs in a sentence are not a table."""
    source = (
        'def f():\n    """Return the value.\n\n    Compare the values with\n'
        f'    {text} in the text.\n    """\n'
    )
    assert _format(source, "sphinx") == (
        'def f():\n    """Return the value.\n\n'
        f'    Compare the values with {text} in the text.\n    """\n'
    )
