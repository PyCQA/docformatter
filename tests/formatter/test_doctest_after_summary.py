"""Do not join a doctest that follows the summary into it."""

import io

import pytest

from docformatter import Configurater, Formatter


def _formatter(*args):
    configuration = Configurater(["docformatter", *args, "-"])
    configuration.do_parse_arguments()
    return Formatter(configuration.args, io.StringIO(), io.StringIO(), io.StringIO())


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.3")
@pytest.mark.parametrize("args", [[], ["--black"]])
@pytest.mark.parametrize(
    "summary, expected_summary",
    [
        ("Add two numbers", "Add two numbers."),
        ("Add two numbers.", "Add two numbers."),
        ("Add two numbers\n    and return the sum", "Add two numbers and return the sum."),
    ],
)
@pytest.mark.parametrize(
    "examples",
    [
        "    >>> add(1, 2)\n    3\n",
        "    >>> add(1, 2)\n    3\n\n    >>> add(3, 4)\n    7\n",
        "    >>> add(5 - 4, 2)\n    3\n",
    ],
)
def test_doctest_ends_summary(summary, expected_summary, examples, args):
    """A doctest right after the summary starts the description."""
    source = (
        "def add(a, b):\n"
        f'    """{summary}\n'
        f"{examples}"
        '    """\n'
        "    return a + b\n"
    )
    expected = (
        "def add(a, b):\n"
        f'    """{expected_summary}\n'
        "\n"
        f"{examples}"
        '    """\n'
        "    return a + b\n"
    )
    formatter = _formatter(*args)
    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.3")
@pytest.mark.parametrize("args", [[], ["--black"]])
@pytest.mark.parametrize(
    "summary",
    [
        "Add two numbers. Both can be negative.",
        "Add two\n    numbers. Both can be negative.",
    ],
)
@pytest.mark.parametrize(
    "block",
    [
        "    >>> add(1, 2)\n    3\n",
        "    >>> add(1, 2)\n    3\n\n    >>> add(3, 4)\n    7\n",
        "    >>> add(None, None)\n",
        "    Args:\n        a: the first number.\n",
    ],
)
def test_block_is_not_joined_to_a_moved_sentence(summary, block, args):
    """A sentence moved from the summary ends before a doctest or a section."""
    source = f'def add(a, b):\n    """{summary}\n{block}    """\n    return a + b\n'
    expected = (
        "def add(a, b):\n"
        '    """Add two numbers.\n'
        "\n"
        "    Both can be negative.\n"
        "\n"
        f"{block}"
        '    """\n'
        "    return a + b\n"
    )
    formatter = _formatter(*args)
    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected
