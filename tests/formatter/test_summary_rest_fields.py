"""Preserve reST field indentation when splitting a summary."""

import io

import pytest

from docformatter import Configurater, Formatter


@pytest.mark.integration
@pytest.mark.parametrize("separator", ["", "\n", "    \n", "\n\n"])
@pytest.mark.parametrize("wrap", ["0", "88"])
def test_keep_rest_field_list_after_summary(separator, wrap):
    """The moved sentence and following fields remain separate and aligned."""
    configuration = Configurater(
        [
            "docformatter",
            "--pre-summary-newline",
            "--make-summary-multi-line",
            "--wrap-descriptions",
            wrap,
            "-",
        ]
    )
    configuration.do_parse_arguments()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )
    fields = (
        "    :param value: The value to be transformed.\n"
        "    :returns: The resulting value.\n"
    )
    source = (
        'def convert(value):\n    """\n'
        "    Return a result. Update the value.\n"
        + separator
        + fields
        + '    """\n    return value\n'
    )
    expected = (
        'def convert(value):\n    """\n'
        "    Return a result.\n\n"
        "    Update the value.\n\n" + fields + '    """\n    return value\n'
    )

    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected
