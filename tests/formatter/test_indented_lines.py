"""Tests that lines below a less indented line are not joined with it."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter.configuration import Configurater
from docformatter.format import Formatter


def _format(source, style="sphinx"):
    """Format source with the default options except for the style."""
    configurater = Configurater(["docformatter", "--style", style, ""])
    configurater.do_parse_arguments()
    formatter = Formatter(configurater.args, sys.stderr, sys.stdin, sys.stdout)

    return formatter._do_format_code(source)


def _source(text, indentation="    "):
    """Return a function or a module with text as docstring."""
    docstring = "\n".join(f"{indentation}{line}".rstrip() for line in text.split("\n"))
    docstring = f'{indentation}"""{docstring.lstrip()}\n{indentation}"""\n'

    return f"def work(name):\n{docstring}" if indentation else docstring


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1.2")
@pytest.mark.parametrize("indentation", ["", "    "])
@pytest.mark.parametrize(
    "lines",
    [
        # a definition list
        "verbose\n    If True, messages about the progress are\n    printed out.\nforce",
        # a command and code right after a sentence
        "Install the package first.\n  pip install package",
        "Each result gets a line of its own, so that other\n"
        "scripts can read them.\n\n"
        "for value in load_values(name):\n    print(value)",
        # JSON
        '{\n    "is_enabled": true,\n    "names": [\n        "first"\n    ]\n}',
    ],
)
@pytest.mark.parametrize("after", ["", "\n\nThe results are written to a file."])
def test_indented_lines_are_kept(indentation, lines, after):
    """Keep definition lists, commands, code, and JSON."""
    source = _source(f"Work with the results.\n\n{lines}{after}", indentation)

    assert _format(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1")
@pytest.mark.parametrize(
    "rest, style",
    [
        (":param name: The name of the file,\n    with the suffix.", "sphinx"),
        ("Args:\n    name: The name of the file.", "google"),
        ("See\n    https://docformatter.readthedocs.io/en/latest/", "sphinx"),
    ],
)
def test_text_without_indented_lines_is_wrapped(rest, style):
    """Fields, Google sections, and links don't keep other text from being wrapped."""
    source = _source(f"Work with the results.\n\nThe results are\nwritten.\n\n{rest}")

    assert "    The results are written.\n" in _format(source, style)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1")
def test_summary_on_several_lines_is_wrapped():
    """Only the first line of a summary starts right after the quotes."""
    source = _source("Work with the\nresults and write them\nto a file.")

    assert _format(source) == _source(
        "Work with the results and write them to a file."
    ).replace("\n    \"\"\"\n", "\"\"\"\n")
