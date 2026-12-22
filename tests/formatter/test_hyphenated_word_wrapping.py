"""Do not split a hyphenated word across two lines when wrapping."""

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
def test_hyphenated_word_is_not_split(args, source, expected):
    """A hyphenated word moves to the next line as a whole."""
    formatter = _formatter(*args)
    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected


@pytest.mark.integration
def test_rewrapping_keeps_hyphenated_word_intact():
    """Reformatting at a wider width must not turn 'well-known' into 'well- known'."""
    source = (
        "def f():\n"
        '    """Wrap a callable.\n'
        "\n"
        "    Wrap the given function object so that it still behaves "
        "like a well-known function.\n"
        '    """\n'
    )
    formatted = _formatter()._do_format_code(source)
    rewrapped = _formatter("--wrap-descriptions", "88")._do_format_code(formatted)
    assert "well-known function" in rewrapped
    assert "well- known" not in rewrapped
