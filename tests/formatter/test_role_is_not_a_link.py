"""Keep reST roles and words that only look like a URL scheme in one piece."""

# Standard Library Imports
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import Formatter


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.3.3")
@pytest.mark.parametrize("args", [[""]])
@pytest.mark.parametrize(
    "word", [":file:`/etc/app/config.toml`", "profile:read", "path/to/file:12"]
)
def test_role_or_word_is_not_split(word, test_args, args):
    """Wrap the text around the word like any other text."""
    source = (
        "def f():\n"
        '    """Short summary.\n'
        "\n"
        "    This description is longer than one line and then comes a word like"
        f" {word} in the middle.\n"
        '    """\n'
    )
    expected = source.replace(f" {word}", f"\n    {word}")
    formatter = Formatter(test_args, sys.stderr, sys.stdin, sys.stdout)

    assert formatter._do_format_code(source) == expected
    assert formatter._do_format_code(expected) == expected
