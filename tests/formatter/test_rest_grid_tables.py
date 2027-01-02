"""Keep the rows of reST grid tables."""

import io

import pytest

from docformatter import Configurater, Formatter

TABLE = (
    "    +------+-------+\n"
    "    | name | value |\n"
    "    +======+=======+\n"
    "    | a    | 1     |\n"
    "    +------+-------+\n"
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
        "    +-----+  +-----+\n    | one |  | two |\n    +-----+  +-----+\n",
    ],
)
@pytest.mark.parametrize(
    "after",
    ["", "\n    Args:\n        name: The name.\n", "\n    :param name: The name.\n"],
)
def test_grid_table_is_not_wrapped(table, after, style):
    """The rows of a table are not joined."""
    source = f'def f(name):\n    """Return the value.\n\n{table}{after}    """\n'
    assert _format(source, style) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1")
def test_text_with_a_plus_sign_is_wrapped():
    """A plus sign and dashes in a sentence are not a table."""
    source = (
        'def f():\n    """Return the value.\n\n    Add the numbers with\n'
        '    +- or -+ in the text.\n    """\n'
    )
    assert _format(source, "sphinx") == (
        'def f():\n    """Return the value.\n\n'
        '    Add the numbers with +- or -+ in the text.\n    """\n'
    )
