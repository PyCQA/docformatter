"""Tests that the lines of an indented block are not joined."""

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


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1.2")
@pytest.mark.parametrize("indentation", ["", "    "])
@pytest.mark.parametrize(
    "block",
    [
        "python first.py          # write the results\npython second.py --lint",
        "values = load()\nfor value in values:\n    print(value)\n\nclose()",
        "version  allowed\n-------  -------\n>=2      True\n<2       False",
    ],
)
@pytest.mark.parametrize("after", ["", "\nThe results are written to a file.\n"])
def test_indented_block_is_kept(indentation, block, after):
    """Keep the lines and the indentation of commands, code, and tables."""
    lines = [
        "Work with the results.",
        "",
        "Both of these are needed.",
        "",
        *(f"    {line}".rstrip() for line in block.split("\n")),
        *after.splitlines(),
    ]
    docstring = "\n".join(f"{indentation}{line}".rstrip() for line in lines).lstrip()
    source = f'{indentation}"""{docstring}\n{indentation}"""\n'
    if indentation:
        source = f"def work():\n{source}"

    assert _format(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1.2")
def test_indented_block_after_summary_is_kept():
    """The block can be the first paragraph of the description."""
    source = (
        '"""Write the results.\n'
        "\n"
        "    python first.py\n"
        "    python second.py\n"
        "\n"
        "The second script needs the results of the first.\n"
        '"""\n'
    )

    assert _format(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2", "docformatter_10.1.1.2")
@pytest.mark.parametrize("indentation", ["", "    "])
@pytest.mark.parametrize(
    "block",
    ["python first.py\npython second.py", "- the first item\n- the second item"],
)
@pytest.mark.parametrize("after", ["", "\nThe results are written to a file.\n"])
def test_sentence_moved_from_summary_is_not_part_of_block(indentation, block, after):
    """A sentence that is moved before an indented block isn't indented with it."""

    def _source(text):
        docstring = "\n".join(f"{indentation}{line}".rstrip() for line in text).lstrip()
        docstring = f'{indentation}"""{docstring}\n{indentation}"""\n'
        return f"def work():\n{docstring}" if indentation else docstring

    rest = ["", *(f"    {line}" for line in block.split("\n")), *after.splitlines()]

    assert _format(
        _source(["Work with the results. Both of these are", "needed for it.", *rest])
    ) == _source(
        ["Work with the results.", "", "Both of these are needed for it.", *rest]
    )
    assert _format(
        _source(["Work with the results. Both of these are needed.", *rest])
    ) == _source(["Work with the results.", "", "Both of these are needed.", *rest])


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2", "docformatter_10.1.1.2")
@pytest.mark.parametrize("indentation", ["", "    "])
@pytest.mark.parametrize(
    "block",
    [
        "cache = make_cache(1)\n\n@cache(3600)\ndef view(request):\n    pass",
        ">>> cache = make_cache(1)\n>>> cache.size\n1",
        "- the first item\n- the second item",
    ],
)
def test_sentence_on_its_own_line_is_not_part_of_block(indentation, block):
    """A sentence keeps its indentation if the summary above it has several lines."""

    def _source(text):
        docstring = "\n".join(f"{indentation}{line}".rstrip() for line in text).lstrip()
        docstring = f'{indentation}"""{docstring}\n{indentation}"""\n'
        return f"def work():\n{docstring}" if indentation else docstring

    rest = ["Use like::", "", *(f"    {line}" for line in block.split("\n"))]

    assert _format(
        _source(["Return a function that gets", "the arguments of the cache.", *rest])
    ) == _source(["Return a function that gets the arguments of the cache.", "", *rest])


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2", "docformatter_10.1.1.2")
@pytest.mark.parametrize(
    "summary",
    [
        "Open the file. Use it like this:",
        "Open the file. Use it like this::",
        "Open the\n    file. Use it like this:",
        "Open the file. Use\n    it like this:",
    ],
)
@pytest.mark.parametrize("after", ["", "\n\n    It has to be closed."])
@pytest.mark.parametrize(
    "block", ["first()\n        last()", "first()\n\n        last()"]
)
def test_block_below_moved_sentence_is_not_joined(summary, after, block):
    """Code stays on its own lines if the sentence above it leaves the summary."""
    colon = summary[summary.index(":") :]

    assert (
        _format(f'''\
def work():
    """{summary}
        {block}{after}
    """
''')
        == f'''\
def work():
    """Open the file.

    Use it like this{colon}
        {block}{after}
    """
'''
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2", "docformatter_10.1.1.2")
def test_block_below_moved_sentence_without_colon_is_not_joined():
    """The indentation shows the code if the sentence has no colon."""
    assert (
        _format('''\
def work():
    """Generate the clauses of
    the query. For example, the SQL could be
        LEFT JOIN a
        ON (b.id = a.id)

    All names are quoted.
    """
''')
        == '''\
def work():
    """Generate the clauses of the query.

    For example, the SQL could be
        LEFT JOIN a
        ON (b.id = a.id)

    All names are quoted.
    """
'''
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2")
def test_text_below_moved_sentence_is_joined():
    """Text with the indentation of the docstring is still a part of the sentence."""
    assert (
        _format('''\
def work():
    """Open the file. It takes two values:
    the name and the mode.

    The mode is optional.
    """
''')
        == '''\
def work():
    """Open the file.

    It takes two values: the name and the mode.

    The mode is optional.
    """
'''
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1")
def test_text_without_indented_block_is_wrapped():
    """Text before a Google section is wrapped if only the section is indented."""
    source = (
        "def work(name):\n"
        '    """Work with the results.\n'
        "\n"
        "    The results are\n"
        "    written to a file.\n"
        "\n"
        "    Args:\n"
        "\n"
        "        name: The name of the file.\n"
        '    """\n'
    )

    assert "    The results are written to a file.\n" in _format(source, "google")
