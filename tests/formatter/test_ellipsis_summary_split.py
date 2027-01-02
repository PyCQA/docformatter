"""Do not treat an ellipsis as the end of a summary sentence."""

import io

import pytest

from docformatter import Configurater, Formatter


def _formatter():
    configuration = Configurater(["docformatter", "-"])
    configuration.do_parse_arguments()
    return Formatter(
        configuration.args, io.StringIO(), io.StringIO(), io.StringIO()
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_5.1.2.1")
@pytest.mark.parametrize(
    "source, expected",
    [
        (
            (
                "def f():\n"
                '    """Loads data from the file... then returns it cleaned."""\n'
                "    pass\n"
            ),
            (
                "def f():\n"
                '    """Loads data from the file... then returns it cleaned."""\n'
                "    pass\n"
            ),
        ),
        (
            (
                "def f():\n"
                '    """Wait for it... Done.\n'
                "\n"
                "    After.\n"
                '    """\n'
                "    pass\n"
            ),
            (
                "def f():\n"
                '    """Wait for it... Done.\n'
                "\n"
                "    After.\n"
                '    """\n'
                "    pass\n"
            ),
        ),
        (
            (
                "def f():\n"
                '    """Loads data from the file... then returns it cleaned.\n'
                "\n"
                "    More details here.\n"
                '    """\n'
                "    pass\n"
            ),
            (
                "def f():\n"
                '    """Loads data from the file... then returns it cleaned.\n'
                "\n"
                "    More details here.\n"
                '    """\n'
                "    pass\n"
            ),
        ),
        (
            (
                "def f():\n"
                '    """See docs...\n'
                "\n"
                "    :param x: value\n"
                '    """\n'
                "    pass\n"
            ),
            (
                "def f():\n"
                '    """See docs...\n'
                "\n"
                "    :param x: value\n"
                '    """\n'
                "    pass\n"
            ),
        ),
    ],
)
def test_ellipsis_does_not_end_summary(source, expected):
    """An ellipsis is not a sentence boundary."""
    formatter = _formatter()
    formatted = formatter._do_format_code(source)
    assert formatted == expected
    assert formatter._do_format_code(formatted) == expected
