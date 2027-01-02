"""Keep the structure of a docstring that starts with a section header."""

import io

import pytest

from docformatter import Configurater, Formatter


def _format(source, *args):
    configuration = Configurater(["docformatter", *args, "-"])
    configuration.do_parse_arguments()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )
    return formatter._do_format_code(source)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.7.1")
@pytest.mark.parametrize("newline", ["\n", "\r\n"])
@pytest.mark.parametrize("style", ["sphinx", "numpy", "google", "epytext"])
@pytest.mark.parametrize(
    "docstring",
    [
        (
            "    Parameters\n"
            "    ----------\n"
            "    x : int\n"
            "        The number of things to count.\n"
            "    y : str, optional\n"
            "        The name.\n"
            "\n"
            "    Returns\n"
            "    -------\n"
            "    int\n"
        ),
        "    Args:\n        x: The number of things to count.\n        y: The name.\n",
        "    Returns:\n        The number of things.\n",
        (
            "    Counting\n"
            "    ========\n"
            "    Count things. Things can be of any type.\n"
            "\n"
            "    More text.\n"
        ),
    ],
)
def test_leading_section_header(docstring, style, newline):
    """A docstring without a summary keeps its sections as they are."""
    source = f'def f(x, y):\n    """\n{docstring}    """\n'.replace("\n", newline)
    assert _format(source, "--style", style) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.7.1")
@pytest.mark.parametrize("text", ["Notes on the format", "Returns: the count"])
def test_summary_with_a_section_name(text):
    """A summary that only starts with a section name is still formatted."""
    source = f'def f():\n    """\n    {text}\n    """\n'
    assert _format(source) == f'def f():\n    """{text}."""\n'
