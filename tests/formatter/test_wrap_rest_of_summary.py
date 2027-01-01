"""Wrap sentences moved from the summary to a description that isn't wrapped."""

# Standard Library Imports
import io

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Configurater, Formatter


def _format(source, *options):
    configuration = Configurater(["docformatter", *options, "-"])
    configuration.do_parse_arguments()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )

    return formatter._do_format_code(source)


SOURCE = '''\
def invoke(self):
    """Invokes the command with the arguments of the current
    context.  This will always terminate the application after a call.  If this
    is not wanted, ``SystemExit`` needs to be caught.

    - the first item of a list which is longer than the given maximum line length
    - the second item
    """
'''


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2", "docformatter_10.1")
@pytest.mark.parametrize(
    "options, expected",
    [
        pytest.param(
            ["--wrap-descriptions", "72"],
            '''\
def invoke(self):
    """Invokes the command with the arguments of the current context.

    This will always terminate the application after a call.  If this is
    not wanted, ``SystemExit`` needs to be caught.

    - the first item of a list which is longer than the given maximum line length
    - the second item
    """
''',
            id="72_columns",
        ),
        pytest.param(
            ["--wrap-descriptions", "88"],
            '''\
def invoke(self):
    """Invokes the command with the arguments of the current context.

    This will always terminate the application after a call.  If this is not wanted,
    ``SystemExit`` needs to be caught.

    - the first item of a list which is longer than the given maximum line length
    - the second item
    """
''',
            id="88_columns",
        ),
        pytest.param(
            ["--wrap-descriptions", "0"],
            '''\
def invoke(self):
    """Invokes the command with the arguments of the current context.

    This will always terminate the application after a call.  If this is not wanted, ``SystemExit`` needs to be caught.

    - the first item of a list which is longer than the given maximum line length
    - the second item
    """
''',  # noqa: E501
            id="wrapping_disabled",
        ),
    ],
)
def test_sentences_moved_from_summary_are_wrapped(options, expected):
    result = _format(SOURCE, *options)

    assert result == expected
    assert _format(result, *options) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.1")
def test_first_line_of_original_description_is_left_alone():
    source = '''\
def invoke(self):
    """Invokes the command.

    This line was already too long before formatting and the description has a list.

    - item
    """
'''

    assert _format(source) == source
