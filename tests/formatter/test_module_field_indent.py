"""Tests for wrapping the fields of a module docstring."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter.format import Formatter

NO_ARGS = [""]


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.4.2")
@pytest.mark.parametrize("args", [NO_ARGS])
def test_indent_wrapped_module_field(test_args, args):
    """The wrapped lines of a field are indented when the docstring is not."""
    source = '''\
"""Tools for the thing.

:copyright: (c) 2026 by the authors, see the AUTHORS file for the full list of names.
:license: MIT, see LICENSE for more details.
"""
'''
    expected = '''\
"""Tools for the thing.

:copyright: (c) 2026 by the authors, see the AUTHORS file for the full
    list of names.
:license: MIT, see LICENSE for more details.
"""
'''
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    assert uut._do_format_code(source) == expected
    assert uut._do_format_code(expected) == expected
