"""Keep the lines of Markdown code blocks."""

# Standard Library Imports
import io

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Configurater, Formatter

CODE = "    ```python\n    client = Client()\n    client.get('/')\n    ```\n"
LONG_ENTRY = (
    "        name: The name of the client, which is used in the log and in the user"
    " agent of it.\n"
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
    "after",
    [
        "",
        "\n    Args:\n        name: The name.\n",
        "\n    :param name: The name.\n",
        "\n    @param name: The name.\n",
    ],
)
def test_code_block_is_not_wrapped(after, style):
    """The lines of a code block are not joined."""
    source = (
        'def f(name):\n    """Return the client.\n\n    Use it like this:\n\n'
        f'{CODE}{after}    """\n'
    )
    assert _format(source, style) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1.2")
def test_code_block_in_a_section():
    """Only the section with the code block is left alone."""
    code = CODE.replace("    `", "        `").replace("\n    ", "\n        ")
    source = (
        'def f(name):\n    """Return the client.\n\n'
        f"    Args:\n{LONG_ENTRY}\n"
        f"    Returns:\n        The client, for example:\n{code}\n"
        f'    Example:\n{code}    """\n'
    )
    assert _format(source, "sphinx") == source.replace(
        "agent of it", "agent of\n            it"
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1")
def test_backticks_in_a_sentence_are_not_a_code_block():
    """Text with an inline literal is wrapped."""
    source = (
        'def f():\n    """Return the client.\n\n    Write three backticks as\n'
        '    ```` ``` ```` in the text.\n    """\n'
    )
    assert _format(source, "sphinx") == source.replace("as\n    ", "as ")
