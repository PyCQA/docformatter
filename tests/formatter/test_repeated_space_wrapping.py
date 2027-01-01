"""Module for testing that repeated spaces do not make wrapping unstable."""

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter
from docformatter.strings import do_wrap_text


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5", "docformatter_13.3")
@pytest.mark.parametrize("args", [[""]])
def test_description_with_repeated_spaces_is_wrapped_once(test_args, args):
    """Reach the final line breaks on the first run."""
    source = '''"""Set up the package.

The only module that needs to be imported to use the package; provides
the 'setup' function (which is to be called from the setup script).  Also
indirectly provides the Distribution and Command classes.
"""
'''
    expected = '''"""Set up the package.

The only module that needs to be imported to use the package; provides
the 'setup' function (which is to be called from the setup script). Also
indirectly provides the Distribution and Command classes.
"""
'''
    uut = Formatter(test_args, None, None, None)

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5", "docformatter_13.3")
@pytest.mark.parametrize("args", [[""]])
def test_field_with_repeated_spaces_is_wrapped_once(test_args, args):
    """Fill the lines of a field after its repeated spaces are collapsed."""
    source = '''def get_points(self):
    """Return the points.

    :return: None or  the  object with every  distribution point that was found
    """
'''
    expected = '''def get_points(self):
    """Return the points.

    :return: None or the object with every distribution point that was
        found
    """
'''
    uut = Formatter(test_args, None, None, None)

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == expected


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.5")
def test_do_wrap_text_keeps_repeated_spaces_within_a_line():
    """Only narrow the gaps that a line break would have replaced."""
    assert do_wrap_text("One.  Two.  Three four", 14, "", "") == [
        "One.  Two.",
        "Three four",
    ]


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.5")
def test_do_wrap_text_does_not_add_spaces_to_split_words():
    """Keep a word in one piece after it was split at a hyphen."""
    assert do_wrap_text("aaa bbb  cc well-known", 12, "", "") == [
        "aaa bbb  cc",
        "well-known",
    ]
    assert do_wrap_text("aaaa bbbb.  cc dd well-known", 13, "", "") == [
        "aaaa bbbb. cc",
        "dd well-known",
    ]


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.5")
def test_do_wrap_text_keeps_non_breaking_spaces():
    """Leave non-breaking spaces alone, as textwrap does."""
    assert do_wrap_text("aaa  10\u00a0km bbb", 8, "", "") == [
        "aaa",
        "10\u00a0km",
        "bbb",
    ]
