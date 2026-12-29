"""Do not split the summary in the middle of a sentence."""

# Standard Library Imports
import io

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Configurater, Formatter


def _format(source):
    configuration = Configurater(["docformatter", "-"])
    configuration.do_parse_arguments()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )

    return formatter._do_format_code(source)


@pytest.mark.integration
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
    ],
)
def test_summary_is_not_split_in_the_middle_of_a_sentence(source, expected):
    result = _format(source)

    assert result == expected
    assert _format(result) == expected


@pytest.mark.integration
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
@pytest.mark.parametrize("word", ["attributes", "example", "methods"])
def test_section_name_that_ends_a_sentence(word):
    """A section name in lowercase that ends the summary isn't a section header."""
    source = (
        '"""Look up the value of x, depending on the following\n'
        f"{word}:\n"
        "\n"
        "* one\n"
        "* two\n"
        '"""\n'
    )

    assert _format(source) == source


@pytest.mark.integration
def test_lowercase_section_header_after_summary():
    """A lowercase header with indented entries still starts the description."""
    source = '"""Compute the value\nargs:\n    x: The input.\n"""\n'

    assert _format(source) == source.replace("value\n", "value.\n\n")
