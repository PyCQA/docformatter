"""Do not indent a paragraph that follows several blank lines."""

import io

import pytest

from docformatter import Configurater, Formatter


def _formatter():
    configuration = Configurater(["docformatter", "-"])
    configuration.do_parse_arguments()
    return Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
@pytest.mark.parametrize("blank_lines", [2, 3, 4])
def test_paragraph_after_blank_lines_keeps_indentation(blank_lines):
    """The paragraph keeps the docstring indentation, with no extra space."""
    source = (
        "def f():\n"
        '    """Summary.\n'
        "\n"
        "    First paragraph.\n" + "\n" * blank_lines + "    Second paragraph.\n"
        '    """\n'
    )
    expected = (
        "def f():\n"
        '    """Summary.\n'
        "\n"
        "    First paragraph.\n"
        "\n"
        "    Second paragraph.\n"
        '    """\n'
    )
    formatter = _formatter()
    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected
