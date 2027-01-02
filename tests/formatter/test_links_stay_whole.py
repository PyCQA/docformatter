"""Keep links in one piece when the text around them is wrapped."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter

URL = "https://pygments.org/docs/styles/#getting-a-list-of-available-styles"
LONG_URL = f"{URL}-and-some-more-words"
GOOGLE = ["--style", "google", ""]


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.3")
@pytest.mark.parametrize("link", [URL, LONG_URL, f"<{URL}>"])
@pytest.mark.parametrize(
    "start, indent, args",
    [
        ("Args:\n        theme (str): The name of the color theme, see", 12, GOOGLE),
        ("Returns:\n        The name of the color theme that is used, see", 8, GOOGLE),
        (":param theme: The name of the color theme that is used, see", 8, [""]),
    ],
)
def test_link_is_not_split(start, indent, link, test_args, args):
    """Move a link that does not fit to a line of its own."""
    source = (
        "def f(theme):\n"
        '    """Short summary.\n'
        "\n"
        f"    {start} {link}\n"
        '    """\n'
    )
    expected = source.replace(f" {link}", f"\n{' ' * indent}{link}")
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert formatter._do_format_code(source) == expected
    assert formatter._do_format_code(expected) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.3")
@pytest.mark.parametrize("args", [[""]])
def test_link_before_field_is_not_split(test_args, args):
    """Leave a link alone in the text before a field."""
    source = (
        "def f(theme):\n"
        '    """Short summary.\n'
        "\n"
        "    Use the name of a theme, see `Pygments' styles\n"
        f"    <{URL}>`_\n"
        "    for a list.\n"
        "\n"
        "    :param theme: The name.\n"
        '    """\n'
    )
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert formatter._do_format_code(source) == source
