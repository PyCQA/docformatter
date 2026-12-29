"""Do not join a Google section header that follows the summary into it."""

import io

import pytest

from docformatter import Configurater, Formatter


def _formatter():
    configuration = Configurater(["docformatter", "-"])
    configuration.do_parse_arguments()
    return Formatter(configuration.args, io.StringIO(), io.StringIO(), io.StringIO())


@pytest.mark.integration
@pytest.mark.parametrize(
    "header, entry",
    [
        ("Args:", "x: The input."),
        ("Returns:", "int: The value."),
        ("Yields:", "int: The next value."),
    ],
)
def test_google_section_header_ends_summary(header, entry):
    """A section header right after a summary without a period starts the
    description."""
    source = (
        "def f(x):\n"
        '    """Compute the value\n'
        f"    {header}\n"
        f"        {entry}\n"
        '    """\n'
        "    return x\n"
    )
    expected = (
        "def f(x):\n"
        '    """Compute the value.\n'
        "\n"
        f"    {header}\n"
        f"        {entry}\n"
        '    """\n'
        "    return x\n"
    )
    formatter = _formatter()
    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected


@pytest.mark.integration
def test_section_header_after_summary_with_two_sentences():
    """The summary is split after its first sentence on the first run."""
    source = (
        "def f(x):\n"
        '    """Compute the value of x, using the settings that the caller\n'
        "    has passed in. The result is rounded to the number of digits\n"
        "    from the settings.\n"
        "    Returns:\n"
        "        int: The value.\n"
        '    """\n'
        "    return x\n"
    )
    expected = (
        "def f(x):\n"
        '    """Compute the value of x, using the settings that the caller has passed in.\n'
        "\n"
        "    The result is rounded to the number of digits from the settings.\n"
        "\n"
        "    Returns:\n"
        "        int: The value.\n"
        '    """\n'
        "    return x\n"
    )
    formatter = _formatter()
    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected
