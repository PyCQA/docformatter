"""Do not split the summary in the middle of a sentence."""

# Standard Library Imports
import io

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Configurater, Formatter


def _format(source, *args):
    configuration = Configurater(["docformatter", *args, "-"])
    configuration.do_parse_arguments()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )

    return formatter._do_format_code(source)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2.1")
@pytest.mark.parametrize(
    "source, expected",
    [
        pytest.param(
            '''\
"""Return the area of the
given rectangle, which is
width * height.
"""
''',
            '''\
"""Return the area of the given rectangle, which is width * height."""
''',
            id="asterisk_in_sentence",
        ),
        pytest.param(
            '''\
"""Return the distance between the
two given points on the line, i.e.
``abs(a - b)``.
"""
''',
            '''\
"""Return the distance between the
two given points on the line, i.e.
``abs(a - b)``.
"""
''',
            id="hyphen_in_sentence",
        ),
        pytest.param(
            '''\
"""Mock the process id aspect of the CreateProcess
function.
- the true function is called
- the returned process id is always 42
"""
''',
            '''\
"""Mock the process id aspect of the CreateProcess function.

- the true function is called
- the returned process id is always 42
"""
''',
            id="list_after_second_line",
        ),
        pytest.param(
            '''\
"""Set the timeout of the given
connection.
@param timeout: number of seconds
"""
''',
            '''\
"""Set the timeout of the given connection.

@param timeout: number of seconds
"""
''',
            id="epytext_field_after_second_line",
        ),
        pytest.param(
            '''\
"""Factory for a convenience function that is used to orphan @string_leaf and
then insert multiple new leaves into the same part of the node structure that
@string_leaf had originally occupied.
"""
''',
            '''\
"""Factory for a convenience function that is used to orphan @string_leaf and
then insert multiple new leaves into the same part of the node structure that
@string_leaf had originally occupied.
"""
''',
            id="at_prefix_in_sentence",
        ),
        pytest.param(
            '''\
"""Set the timeout of the given
connection and wait for
- item one
- item two
"""
''',
            '''\
"""Set the timeout of the given connection and wait for.

- item one
- item two
"""
''',
            id="list_after_sentence_without_punctuation",
        ),
        pytest.param(
            '''\
"""Set the timeout of the given
connection
@param timeout: number of seconds
"""
''',
            '''\
"""Set the timeout of the given connection.

@param timeout: number of seconds
"""
''',
            id="epytext_field_after_sentence_without_punctuation",
        ),
    ],
)
def test_summary_is_not_split_in_the_middle_of_a_sentence(source, expected):
    result = _format(source)

    assert result == expected
    assert _format(result) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.3")
@pytest.mark.parametrize(
    "source, expected",
    [
        pytest.param(
            '''\
"""Create a pet
name - the name of the pet
age - the age of the pet
"""
''',
            '''\
"""Create a pet.

name - the name of the pet
age - the age of the pet
"""
''',
            id="parameters_with_hyphens",
        ),
        pytest.param(
            '''\
"""Create a pet
Arguments
- name
- age
"""
''',
            '''\
"""Create a pet.

Arguments
- name
- age
"""
''',
            id="heading_before_list",
        ),
    ],
)
def test_summary_is_split_before_a_list(source, expected):
    assert _format(source) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2.1", "docformatter_13.3")
def test_wrapped_summary_with_at_prefix_is_idempotent():
    source = '''\
def insert_str_child_factory(string_leaf):
    """
    Factory for a convenience function that is used to orphan @string_leaf
    and then insert multiple new leaves into the same part of the node
    structure that @string_leaf had originally occupied.

    Examples:
        pass
    """
'''
    expected = '''\
def insert_str_child_factory(string_leaf):
    """Factory for a convenience function that is used to orphan @string_leaf and then
    insert multiple new leaves into the same part of the node structure that
    @string_leaf had originally occupied.

    Examples:
        pass
    """
'''
    result = _format(source, "--black")

    assert result == expected
    assert _format(result, "--black") == expected
