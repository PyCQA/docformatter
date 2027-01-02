"""Regression for preserving a module docstring during formatting."""

import io

import pytest

from docformatter import Configurater, Formatter


@pytest.mark.integration
@pytest.mark.requirement("docformatter_11.10")
def test_preserve_module_docstring():
    """Keep the module header while formatting a function docstring."""
    header = (
        "#!/usr/bin/env python\n"
        "# Generated file.\n"
        "\n\n"
        '"""license header\n'
        "\n"
        'module description"""\n'
        "\n"
    )
    source = header + 'def example():\n    """function summary"""\n'
    expected = header + 'def example():\n    """Function summary."""\n'
    configuration = Configurater(["docformatter", "-"])
    configuration.flargs = {"preserve-module-docstrings": "true"}
    configuration.do_parse_arguments()
    output = io.StringIO()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(source), output
    )

    formatter.do_format_standard_in(configuration.parser)

    assert output.getvalue() == expected
