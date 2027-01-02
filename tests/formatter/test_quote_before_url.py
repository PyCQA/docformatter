"""Keep quoted text that comes before a wrapped URL."""

import io

import pytest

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
def test_first_line_ends_with_a_quoted_word():
    """A quoted word at the end of the first line does not belong to the URL."""
    source = (
        "def connect(mode):\n"
        '    """Open a connection.\n'
        "\n"
        '    The default is the mode that the server calls "fast" or "standard"\n'
        "    and it is what most programs want. The other modes are described in\n"
        "    the manual at\n"
        "    https://example.com/docs/connection-modes.html\n"
        '    """\n'
    )
    assert _format(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
def test_first_line_ends_with_an_empty_string():
    """An empty string at the end of the first line is kept."""
    source = (
        "class Creation:\n"
        "    def signature(self):\n"
        '        """Return a tuple that identifies a test database.\n'
        "\n"
        '        This takes into account the special cases of ":memory:" and ""\n'
        "        for SQLite since the databases will be distinct despite having\n"
        "        the same name. See\n"
        "        https://www.sqlite.org/inmemorydb.html\n"
        '        """\n'
    )
    assert _format(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
def test_quoted_url_after_several_lines():
    """The opening quote of a quoted URL moves to the line of the URL."""
    source = (
        "def connect(mode):\n"
        '    """Open a connection.\n'
        "\n"
        "    Most programs want the default. The other modes are described in the\n"
        '    manual, on the page "https://example.com/docs/connection-modes.html".\n'
        '    """\n'
    )
    assert _format(source) == (
        "def connect(mode):\n"
        '    """Open a connection.\n'
        "\n"
        "    Most programs want the default. The other modes are described in the\n"
        "    manual, on the page\n"
        '    "https://example.com/docs/connection-modes.html".\n'
        '    """\n'
    )
