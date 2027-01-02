"""Test the --break-on-hyphens and --break-long-words options."""

import ast
import io

import pytest

from docformatter import Configurater, Formatter


def _formatter(*args):
    configuration = Configurater(
        [
            "docformatter",
            "--wrap-summaries",
            "79",
            "--wrap-descriptions",
            "72",
            *args,
            "-",
        ]
    )
    configuration.do_parse_arguments()
    return Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.4", "docformatter_13.3")
@pytest.mark.parametrize(
    "args, source, expected",
    [
        (
            (),
            (
                "def f():\n"
                '    """Wrap a callable.\n'
                "\n"
                "    Wrap the given function object so that it still behaves "
                "like a well-known function.\n"
                '    """\n'
            ),
            (
                "def f():\n"
                '    """Wrap a callable.\n'
                "\n"
                "    Wrap the given function object so that it still behaves "
                "like a\n"
                "    well-known function.\n"
                '    """\n'
            ),
        ),
        (
            (),
            (
                "def f():\n"
                '    """Return a copy of the mapping where every key is '
                'replaced by its well-known alias."""\n'
            ),
            (
                "def f():\n"
                '    """Return a copy of the mapping where every key is '
                "replaced by its\n"
                '    well-known alias."""\n'
            ),
        ),
        (
            (),
            (
                "def f(name):\n"
                '    """Look up a codec.\n'
                "\n"
                "    :param name: The name that is looked up in the registry "
                "of well-known codecs.\n"
                '    """\n'
            ),
            (
                "def f(name):\n"
                '    """Look up a codec.\n'
                "\n"
                "    :param name: The name that is looked up in the registry "
                "of\n"
                "        well-known codecs.\n"
                '    """\n'
            ),
        ),
        (
            ("--style", "google"),
            (
                "def f(name):\n"
                '    """Look up a codec.\n'
                "\n"
                "    Args:\n"
                "        name (str): The name that is looked up in the registry "
                "of well-known codecs.\n"
                '    """\n'
            ),
            (
                "def f(name):\n"
                '    """Look up a codec.\n'
                "\n"
                "    Args:\n"
                "        name (str): The name that is looked up in the registry "
                "of\n"
                "            well-known codecs.\n"
                '    """\n'
            ),
        ),
    ],
)
def test_no_break_on_hyphens_keeps_hyphenated_word(args, source, expected):
    """With --no-break-on-hyphens a hyphenated word moves to the next line whole."""
    formatter = _formatter("--no-break-on-hyphens", *args)
    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.4", "docformatter_10.1.5")
def test_rewrapping_keeps_hyphenated_word_intact():
    """With --no-break-on-hyphens, rewrapping at a wider width keeps 'well-known'."""
    source = (
        "def f():\n"
        '    """Wrap a callable.\n'
        "\n"
        "    Wrap the given function object so that it still behaves "
        "like a well-known function.\n"
        '    """\n'
    )
    formatted = _formatter("--no-break-on-hyphens")._do_format_code(source)
    rewrapped = _formatter(
        "--no-break-on-hyphens", "--wrap-descriptions", "88"
    )._do_format_code(formatted)
    assert "well-known function" in rewrapped
    assert "well- known" not in rewrapped

_HYPHEN_SOURCE = (
    "def f():\n"
    '    """Wrap a callable.\n'
    "\n"
    "    Wrap the given function object so that it still behaves "
    "like a well-known function.\n"
    '    """\n'
)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.4")
def test_default_breaks_on_hyphens_like_textwrap():
    """By default a hyphenated word may be split, as textwrap does."""
    formatted = _formatter()._do_format_code(_HYPHEN_SOURCE)
    assert "like a well-\n    known function." in formatted


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.4", "docformatter_11.7")
def test_break_on_hyphens_from_configuration_file(tmp_path):
    """The option can be turned off in pyproject.toml."""
    config = tmp_path / "pyproject.toml"
    config.write_text("[tool.docformatter]\nbreak-on-hyphens = false\n")
    formatter = _formatter("--config", str(config))
    formatted = formatter._do_format_code(_HYPHEN_SOURCE)
    assert "like a\n    well-known function." in formatted


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.4", "docformatter_11.7.1")
def test_command_line_overrides_configuration_file(tmp_path):
    """--break-on-hyphens on the command line wins over the file."""
    config = tmp_path / "pyproject.toml"
    config.write_text("[tool.docformatter]\nbreak-on-hyphens = false\n")
    formatter = _formatter("--config", str(config), "--break-on-hyphens")
    formatted = formatter._do_format_code(_HYPHEN_SOURCE)
    assert "like a well-\n    known function." in formatted


_LONG_WORD = "y" * 45
_LONG_WORD_SOURCE = (
    "def f():\n"
    '    """Look up.\n'
    "\n"
    f"    The key is {_LONG_WORD} here.\n"
    '    """\n'
)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.4")
def test_default_breaks_long_words_like_textwrap():
    """By default a word longer than the wrap length is split, as textwrap does."""
    formatted = _formatter("--wrap-descriptions", "40")._do_format_code(
        _LONG_WORD_SOURCE
    )
    assert _LONG_WORD not in formatted


@pytest.mark.integration
@pytest.mark.requirement("docformatter_13.2", "docformatter_13.3")
@pytest.mark.parametrize(
    "prefix, word, flags",
    [
        ("", "ConfigurationID", ()),
        ("", "Initialization", ("--close-quotes-on-newline",)),
        ("r", "Configuration", ()),
    ],
)
def test_wrapping_keeps_the_closing_quotes_together(prefix, word, flags):
    """A long word can leave only one or two columns for the closing quotes."""
    source = f'def f():\n    {prefix}"""{word}."""\n'
    formatter = _formatter("--wrap-summaries", "24", *flags)
    formatted = formatter._do_format_code(source)
    assert formatted == f'def f():\n    {prefix}"""{word}.\n    """\n'
    ast.parse(formatted)
    assert formatter._do_format_code(formatted) == formatted


@pytest.mark.integration
@pytest.mark.requirement("docformatter_13.2")
def test_wrapping_keeps_the_opening_quotes_together():
    """A width narrower than the indented quotes must still yield valid Python."""
    formatter = _formatter("--wrap-summaries", "6")
    formatted = formatter._do_format_code('def f():\n    """Hello."""\n')
    ast.parse(formatted)


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.4", "docformatter_13.3")
def test_no_break_long_words_keeps_long_word():
    """With --no-break-long-words a long word moves to its own line whole."""
    formatter = _formatter("--wrap-descriptions", "40", "--no-break-long-words")
    formatted = formatter._do_format_code(_LONG_WORD_SOURCE)
    assert formatted == (
        "def f():\n"
        '    """Look up.\n'
        "\n"
        "    The key is\n"
        f"    {_LONG_WORD}\n"
        "    here.\n"
        '    """\n'
    )
    assert formatter._do_format_code(formatted) == formatted
