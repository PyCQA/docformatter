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
"""Return the distance, where the
result is ``a - b`` for numbers and
the norm of ``x - y`` for vectors.
"""
''',
            '''\
"""Return the distance, where the
result is ``a - b`` for numbers and
the norm of ``x - y`` for vectors.
"""
''',
            id="hyphens_in_literals",
        ),
        pytest.param(
            '''\
"""Return the source, where the
text is `` `a - b` `` for numbers and
it is `` `x - y` `` for vectors.
"""
''',
            '''\
"""Return the source, where the
text is `` `a - b` `` for numbers and
it is `` `x - y` `` for vectors.
"""
''',
            id="hyphens_in_literals_with_backticks",
        ),
        pytest.param(
            '''\
"""Solve the system for the matrix
A using the residual :math:`b - Ax`
as the error :math:`x - y` of the result.
"""
''',
            '''\
"""Solve the system for the matrix
A using the residual :math:`b - Ax`
as the error :math:`x - y` of the result.
"""
''',
            id="hyphens_in_roles",
        ),
        pytest.param(
            '''\
"""Return the product, which
is `a * b` for numbers and
`x @ y` for matrices.
"""
''',
            '''\
"""Return the product, which is `a * b` for numbers and `x @ y` for matrices."""
''',
            id="asterisk_and_at_sign_in_backticks",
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
        pytest.param(
            '''\
"""Create a pet
`name` - the name of the pet
``age`` - the age of the pet
"""
''',
            '''\
"""Create a pet.

`name` - the name of the pet
``age`` - the age of the pet
"""
''',
            id="literals_with_hyphens",
        ),
    ],
)
def test_summary_is_split_before_a_list(source, expected):
    assert _format(source) == expected
