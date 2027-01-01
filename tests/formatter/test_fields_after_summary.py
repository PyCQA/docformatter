"""Do not join a field list that follows the summary into it."""

# Standard Library Imports
import io

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Configurater, Formatter


def _formatter(*args):
    configuration = Configurater(["docformatter", *args, "-"])
    configuration.do_parse_arguments()
    return Formatter(configuration.args, io.StringIO(), io.StringIO(), io.StringIO())


def _check(source, expected, *args):
    formatter = _formatter(*args)
    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.3")
@pytest.mark.parametrize("args", [[], ["--black"], ["--make-summary-multi-line"]])
@pytest.mark.parametrize(
    "summary, expected_summary",
    [
        ("Get the value", "Get the value."),
        ("Get the value.", "Get the value."),
        ("Get the value of\n    the key", "Get the value of the key."),
    ],
)
@pytest.mark.parametrize(
    "fields",
    [
        "    :return: the value\n",
        "    :param x: the key\n    :return: the value\n",
        "    :custom field: some text\n",
    ],
)
def test_field_list_ends_summary(fields, summary, expected_summary, args):
    """A field right after the summary starts the description."""
    source = f'def f(x):\n    """{summary}\n{fields}    """\n    return x\n'
    expected = (
        f'def f(x):\n    """{expected_summary}\n\n{fields}    """\n    return x\n'
    )
    _check(source, expected, *args)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.3")
def test_epytext_field_ends_summary():
    """An Epytext field right after the summary starts the description."""
    fields = "    @return: the value\n"
    _check(
        f'def f(x):\n    """Get the value\n{fields}    """\n    return x\n',
        f'def f(x):\n    """Get the value.\n\n{fields}    """\n    return x\n',
        "--style",
        "epytext",
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2", "docformatter_13.3")
def test_second_sentence_before_field_starts_description():
    """The summary is split the same way on every run."""
    _check(
        'def f(x):\n    """Get the value\n    of the key. It may be old.\n'
        '    :return: the value\n    """\n    return x\n',
        'def f(x):\n    """Get the value of the key.\n\n    It may be old.\n\n'
        '    :return: the value\n    """\n    return x\n',
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2.1")
@pytest.mark.parametrize(
    "role", [":class:`Foo`", ":py:meth:`Foo.bar`", ":keyword:`in`"]
)
def test_role_at_start_of_line_stays_in_summary(role):
    """A role that starts the second line is a part of the summary."""
    _check(
        f'def f():\n    """Get the value from\n    {role} here.\n    """\n',
        f'def f():\n    """Get the value from {role} here."""\n',
    )
