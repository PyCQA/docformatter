"""Leave descriptions alone when their fields don't match the --style option."""

# Standard Library Imports
import io

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Configurater, Formatter

EPYTEXT_FIELDS = "@param x: One.\n    @param y: Two.\n    @return: Three."
SPHINX_FIELDS = ":param x: One.\n    :param y: Two.\n    :return: Three."
GOOGLE_FIELDS = (
    "Args:\n        x: This argument has a description that is longer than the "
    "seventy-two columns.\n        y: Two.\n\n    Returns:\n        Three."
)
CUSTOM_FIELDS = ":calls: One.\n    :see: Two."
LONG_TEXT = (
    "This sentence is longer than the seventy-two columns that a description may "
    "use by default."
)

OTHER_STYLES = [
    pytest.param(style, fields, marks=pytest.mark.requirement(requirement))
    for style, fields, requirement in [
        ("numpy", SPHINX_FIELDS, "docformatter_10.2.1"),
        ("numpy", EPYTEXT_FIELDS, "docformatter_10.2.1"),
        ("numpy", GOOGLE_FIELDS, "docformatter_10.2.1"),
        ("google", SPHINX_FIELDS, "docformatter_10.3.1"),
        ("google", CUSTOM_FIELDS, "docformatter_10.3.1"),
        ("google", EPYTEXT_FIELDS, "docformatter_10.3.1"),
        ("sphinx", EPYTEXT_FIELDS, "docformatter_10.4.1"),
        ("sphinx", GOOGLE_FIELDS, "docformatter_10.4.1"),
        ("epytext", SPHINX_FIELDS, "docformatter_10.6.1"),
        ("epytext", GOOGLE_FIELDS, "docformatter_10.6.1"),
    ]
]


def _format(source, *options):
    configuration = Configurater(
        [
            "docformatter",
            "--wrap-summaries",
            "79",
            "--wrap-descriptions",
            "72",
            *options,
            "-",
        ]
    )
    configuration.do_parse_arguments()
    return Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )._do_format_code(source)


@pytest.mark.integration
@pytest.mark.parametrize("style, fields", OTHER_STYLES)
@pytest.mark.parametrize("text", ["", f"{LONG_TEXT}\n\n    "])
def test_description_with_other_fields_is_kept(style, fields, text):
    """Neither the fields nor the text before them are wrapped."""
    source = f'def f(x, y):\n    """Do it.\n\n    {text}{fields}\n    """\n'
    assert _format(source, "--style", style) == source


@pytest.mark.integration
@pytest.mark.parametrize("style, fields", OTHER_STYLES)
def test_other_fields_right_after_summary_are_kept(style, fields):
    """The fields are moved to the description without joining them."""
    source = 'def f(x, y):\n    """Do it.\n{}    {}\n    """\n'
    result = _format(source.format("", fields), "--style", style)
    assert result == source.format("\n", fields)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1")
@pytest.mark.parametrize("style", ["epytext", "google", "numpy", "sphinx"])
def test_role_at_start_of_line_is_not_a_field(style):
    """Text is still wrapped when one of its lines starts with a role."""
    source = (
        'def f():\n    """Do it.\n\n    This needs\n    :func:`g` to work.\n    """\n'
    )
    expected = 'def f():\n    """Do it.\n\n    This needs :func:`g` to work.\n    """\n'
    assert _format(source, "--style", style) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1.1")
def test_force_wrap_still_wraps_other_fields():
    """With --force-wrap the fields are ordinary text."""
    source = f'def f(x, y):\n    """Do it.\n\n    {SPHINX_FIELDS}\n    """\n'
    result = _format(source, "--style", "google", "--force-wrap")
    assert ":param x: One. :param y: Two. :return: Three." in result
