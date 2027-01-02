"""The --rest-section-adorns option decides which underlines mark a section header."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter

BODY = (
    "This line of text goes on well past the default length that descriptions are "
    "wrapped at."
)
RECOMMENDED = "[-=`:.'\"~^_*+#]{4,}"


def _function(underline):
    """Return a function whose docstring has a section with the underline."""
    return (
        "def f():\n"
        '    """Do it.\n'
        "\n"
        "    Usage\n"
        f"    {underline}\n"
        f"    {BODY}\n"
        '    """\n'
    )


def _module(underline):
    """Return a module docstring that has a section with the underline."""
    return f'"""Do it.\n\nUsage\n{underline}\n{BODY}\n"""\n'


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.7.1", "docformatter_10.7.1.1")
@pytest.mark.parametrize("build", [_function, _module])
@pytest.mark.parametrize(
    "args, underline",
    [
        ([""], "====="),
        ([""], "==="),
        ([""], "!!!!!"),
        ([""], "$$$$$"),
        (["--rest-section-adorns", "[=]{4,}", ""], "====="),
        (["--rest-section-adorns", "[!]{2,}", ""], "!!"),
        (["--rest-section-adorns", RECOMMENDED, ""], "-----"),
    ],
)
def test_section_with_matching_underline_is_kept(build, underline, test_args, args):
    """Leave a section alone when the regex matches its underline."""
    source = build(underline)
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert formatter._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.7.1.1")
@pytest.mark.parametrize("build", [_function, _module])
@pytest.mark.parametrize(
    "args, underline",
    [
        ([""], "!!!"),
        (["--rest-section-adorns", "[~]{4,}", ""], "====="),
        (["--rest-section-adorns", "[=]{4,}", ""], "==="),
        (["--rest-section-adorns", "[=]{4,}", ""], "=====~"),
        (["--rest-section-adorns", RECOMMENDED, ""], "!!!!!"),
        (["--rest-section-adorns", RECOMMENDED, ""], "USAGE"),
    ],
)
def test_section_with_other_underline_is_wrapped(build, underline, test_args, args):
    """Wrap the text when the regex does not match the whole underline."""
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert f"Usage {underline} This line" in formatter._do_format_code(build(underline))


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.2.3")
@pytest.mark.parametrize("name", ["Notes", "Attributes", "Methods"])
@pytest.mark.parametrize("args", [["--rest-section-adorns", "[~]{4,}", ""]])
def test_numpy_section_is_kept_with_other_adornments(test_args, args, name):
    """Keep NumPy sections whatever the reST adornments are."""
    source = _function("-----").replace("Usage", name)
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert formatter._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.7.1")
@pytest.mark.parametrize("args", [[""]])
@pytest.mark.parametrize(
    "title, underline",
    [
        ("sphinx.util.docutils", "~~~~~~~~~~~~~~~~~~~~"),
        ("Command-line interface", "======================"),
        ("Clustering package (:mod:`scipy.cluster`)", "=" * 41),
    ],
)
def test_section_title_with_punctuation_is_kept(title, underline, test_args, args):
    """Keep a punctuated title if a matching underline repeats one character."""
    summary = f'"""{title}\n{underline}\n\nText.\n"""\n'
    description = f'"""Do it.\n\n{title}\n{underline}\n{BODY}\n"""\n'
    mixed = description.replace(underline, "=-=-=-")
    short = description.replace(underline, "===")
    # An adornment line after a blank line is a transition, not an underline.
    transition = f'"""Do it.\n\n{BODY}\n\n{underline}\n\nText.\n"""\n'
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert formatter._do_format_code(summary) == summary
    assert formatter._do_format_code(description) == description
    assert f"{title} =-=-=- This" in formatter._do_format_code(mixed)
    assert f"{title} === This" in formatter._do_format_code(short)
    assert BODY not in formatter._do_format_code(transition)
