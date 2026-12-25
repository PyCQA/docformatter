"""Do not end a wrapped summary line with a colon."""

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


@pytest.mark.integration
@pytest.mark.parametrize("options", [[], ["--make-summary-multi-line"]])
def test_summary_is_stable_when_it_wraps_at_a_colon(options):
    """A second run must not move the text after the colon to the description."""
    source = (
        "def f(user):\n"
        '    """Return the settings, sorted by name, in this order: name, size."""\n'
    )
    options = ["--wrap-summaries", "58", *options]
    result = _format(source, *options)

    assert "in this\n    order: name, size." in result
    assert _format(result, *options) == result


@pytest.mark.integration
def test_colon_at_the_end_of_a_source_line_still_ends_the_summary():
    """A colon that ends a line in the source still starts the description."""
    source = 'def f():\n    """Return, in this order:\n    name, size.\n    """\n'

    assert '"""Return, in this order:\n\n    name, size.\n' in _format(source)
