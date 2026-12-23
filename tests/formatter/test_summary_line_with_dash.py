"""Test that a dash in a later line does not cut the summary in two."""

import sys

import pytest

from docformatter import Formatter

NO_ARGS = [""]


@pytest.mark.integration
@pytest.mark.parametrize("args", [NO_ARGS])
@pytest.mark.parametrize(
    "source",
    [
        '''\
def generate_urls():
    """Generate the URLs that were left out of the first list, so that each
    driver of a backend, whether from --dburi or --dbdriver, is used with each
    --dburi of that backend.

    The rest of the docstring.
    """
''',
        '''\
def codelength():
    """A self-loop is one transition that keeps the walker in place, so it
    counts once toward the visit rate, given by the sum over all of the nodes
    (2 * a - b) of the network."""
''',
    ],
)
def test_keep_sentence_before_line_with_dash(test_args, args, source):
    """Keep the sentence when the third line has an option or a minus sign."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert uut._do_format_code(source) == source


@pytest.mark.integration
@pytest.mark.parametrize("args", [NO_ARGS])
def test_split_after_sentence_before_list(test_args, args):
    """Split between the summary and the list, not inside the summary."""
    uut = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)
    source = '''\
def resolve():
    """Navigate current directory tree, returning node matching path or
    creating a new one, if missing.
    - path: path of the node to search
    - create: create nodes if they do not exist
    """
'''
    expected = '''\
def resolve():
    """Navigate current directory tree, returning node matching path or
    creating a new one, if missing.

    - path: path of the node to search
    - create: create nodes if they do not exist
    """
'''

    result = uut._do_format_code(source)

    assert result == expected
    assert uut._do_format_code(result) == expected
