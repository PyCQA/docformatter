"""Module for testing that link text wrapped over two lines keeps its spaces."""

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
@pytest.mark.parametrize("args", [[""]])
def test_wrapped_link_text_in_module_docstring(test_args, args):
    """Keep the space between the lines when the docstring is not indented."""
    source = '''"""Convert a bytestream to Unicode.

It is heavily based on code from Mark Pilgrim's `Universal
Feed Parser <https://pypi.org/project/feedparser/>`_.
"""
'''
    expected = '''"""Convert a bytestream to Unicode.

It is heavily based on code from Mark Pilgrim's
`Universal Feed Parser <https://pypi.org/project/feedparser/>`_.
"""
'''
    uut = Formatter(test_args, None, None, None)

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.5")
@pytest.mark.parametrize("args", [[""]])
def test_wrapped_link_text_in_function_docstring(test_args, args):
    """Keep a single space between the lines when the docstring is indented."""
    source = '''def convert():
    """Convert a bytestream to Unicode.

    It is heavily based on code from Mark Pilgrim's `Universal
    Feed Parser <https://pypi.org/project/feedparser/>`_.
    """
'''
    expected = '''def convert():
    """Convert a bytestream to Unicode.

    It is heavily based on code from Mark Pilgrim's
    `Universal Feed Parser <https://pypi.org/project/feedparser/>`_.
    """
'''
    uut = Formatter(test_args, None, None, None)

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == expected
