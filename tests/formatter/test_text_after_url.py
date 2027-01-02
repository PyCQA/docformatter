"""Wrap the text that follows a URL on the same line without extra spaces."""

# Standard Library Imports
import io

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Configurater, Formatter


def _format(source):
    configuration = Configurater(["docformatter", "--wrap-descriptions", "72", "-"])
    configuration.do_parse_arguments()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )
    formatted = formatter._do_format_code(source)
    assert formatter._do_format_code(formatted) == formatted
    return formatted


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
def test_text_after_url_in_function_docstring():
    """The next line's indentation isn't kept as spaces inside the text."""
    source = (
        "def f():\n"
        '    """Summary line.\n'
        "\n"
        "    It was compiled from the index at\n"
        "    http://www.iana.org/assignments/uri-schemes (revised 2005-11-28)\n"
        "    and an older list at http://www.w3.org/Addressing/schemes.html.\n"
        '    """\n'
    )
    assert _format(source) == (
        "def f():\n"
        '    """Summary line.\n'
        "\n"
        "    It was compiled from the index at\n"
        "    http://www.iana.org/assignments/uri-schemes\n"
        "    (revised 2005-11-28) and an older list at\n"
        "    http://www.w3.org/Addressing/schemes.html.\n"
        '    """\n'
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
def test_text_after_url_in_module_docstring():
    """The line after the URL doesn't start with a space."""
    source = (
        '"""Summary line.\n'
        "\n"
        "It was compiled from the index at\n"
        "http://www.iana.org/assignments/uri-schemes (revised 2005-11-28)\n"
        "and an older list at http://www.w3.org/Addressing/schemes.html.\n"
        '"""\n'
    )
    assert _format(source) == (
        '"""Summary line.\n'
        "\n"
        "It was compiled from the index at\n"
        "http://www.iana.org/assignments/uri-schemes\n"
        "(revised 2005-11-28) and an older list at\n"
        "http://www.w3.org/Addressing/schemes.html.\n"
        '"""\n'
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
def test_text_after_url_on_three_lines():
    """Every line between two URLs is wrapped as one paragraph."""
    source = (
        "class Schemes:\n"
        '    """Summary line.\n'
        "\n"
        "    The first list which the registry keeps for everybody is found at\n"
        "    https://www.example.org/assignments/schemes (it was\n"
        "    revised in 2005) and\n"
        "    the second one is at https://www.example.org/addressing/schemes.html\n"
        '    """\n'
    )
    assert _format(source) == (
        "class Schemes:\n"
        '    """Summary line.\n'
        "\n"
        "    The first list which the registry keeps for everybody is found at\n"
        "    https://www.example.org/assignments/schemes\n"
        "    (it was revised in 2005) and the second one is at\n"
        "    https://www.example.org/addressing/schemes.html\n"
        '    """\n'
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
def test_text_after_url_before_field_list():
    """The text between a URL and a field list is wrapped the same way."""
    source = (
        "def f(x):\n"
        '    """Summary line.\n'
        "\n"
        "    It was compiled from the index at\n"
        "    http://www.iana.org/assignments/uri-schemes (revised 2005-11-28)\n"
        "    and it is used by everything here.\n"
        "\n"
        "    :param x: The value to process.\n"
        '    """\n'
    )
    assert _format(source) == (
        "def f(x):\n"
        '    """Summary line.\n'
        "\n"
        "    It was compiled from the index at\n"
        "    http://www.iana.org/assignments/uri-schemes\n"
        "    (revised 2005-11-28) and it is used by everything here.\n"
        "\n"
        "    :param x: The value to process.\n"
        '    """\n'
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_tab_after_url_before_another_url(newline):
    """A tab between the URL and the text isn't kept as extra spaces."""
    source = (
        "def f():\n"
        '\t"""Summary line.\n'
        "\n"
        "\tIt was compiled from the index at\n"
        "\thttp://www.iana.org/assignments/uri-schemes\t(revised 2005-11-28)\n"
        "\tand an older list at http://www.w3.org/Addressing/schemes.html.\n"
        '\t"""\n'
    )
    expected = (
        "def f():\n"
        '\t"""Summary line.\n'
        "\n"
        "\tIt was compiled from the index at\n"
        "\thttp://www.iana.org/assignments/uri-schemes\n"
        "\t(revised 2005-11-28) and an older list at\n"
        "\thttp://www.w3.org/Addressing/schemes.html.\n"
        '\t"""\n'
    )
    assert _format(source.replace("\n", newline)) == expected.replace("\n", newline)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_tab_after_url_before_field_list(newline):
    """A tab between the URL and the text before a field list is dropped too."""
    source = (
        "def f(x=None):\n"
        '\t"""Summary line.\n'
        "\n"
        "\tSee the reference at\n"
        "\thttps://example.com/long/catalog/reference/page.html\tremaining words\n"
        "\tnext words\n"
        "\t:param x: A value.\n"
        '\t"""\n'
    )
    expected = (
        "def f(x=None):\n"
        '\t"""Summary line.\n'
        "\n"
        "\tSee the reference at\n"
        "\thttps://example.com/long/catalog/reference/page.html\n"
        "\tremaining words next words\n"
        "\t:param x: A value.\n"
        '\t"""\n'
    )
    assert _format(source.replace("\n", newline)) == expected.replace("\n", newline)
