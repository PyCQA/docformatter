"""Add the space that reST needs between a field name and a link."""

# Standard Library Imports
import io

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Configurater, Formatter


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.4.3.1")
@pytest.mark.parametrize("field", ["param x", "return", "raises ValueError"])
@pytest.mark.parametrize(
    "link", ["https://example.com/a", "`link <https://example.com>`_"]
)
def test_space_is_added_between_field_name_and_link(field, link):
    """A field name that is directly followed by a link is not a field in reST."""
    configuration = Configurater(["docformatter", "--style", "sphinx", "-"])
    configuration.do_parse_arguments()
    formatter = Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )
    source = 'def f(x):\n    """Do it.\n\n    :{}:{}{}\n    """\n'

    result = formatter._do_format_code(source.format(field, "", link))

    assert result == source.format(field, " ", link)
