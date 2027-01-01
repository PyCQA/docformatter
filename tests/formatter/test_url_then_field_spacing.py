"""Keep prose after a wrapped URL aligned when a field list follows."""

import io

import pytest

from docformatter import Configurater, Formatter


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/very/long/path/to/docs",
        "https://github.com/PyCQA/docformatter",
    ],
)
@pytest.mark.parametrize("wrap", ["72", "88"])
def test_no_leading_space_after_url_before_field(url, wrap):
    """Prose after a URL keeps the description indent when fields follow."""
    configuration = Configurater(
        [
            "docformatter",
            "--wrap-descriptions",
            wrap,
            "-",
        ]
    )
    configuration.do_parse_arguments()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )
    source = (
        "def f():\n"
        '    """Short summary.\n'
        "\n"
        "    Please read the full documentation carefully before using this helper at\n"
        f"    {url}\n"
        "    and then call the function with care.\n"
        "    :param x: The value to process.\n"
        '    """\n'
        "    pass\n"
    )
    formatted = formatter._do_format_code(source)
    assert "\n     and then call" not in formatted
    assert "\n    and then call the function with care.\n" in formatted
    assert formatter._do_format_code(formatted) == formatted
