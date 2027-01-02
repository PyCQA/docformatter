"""Regression for preserving line breaks when wrapping descriptions."""

from io import StringIO

import pytest

from docformatter.__main__ import _main


@pytest.mark.integration
@pytest.mark.requirement("docformatter_10.1.6")
def test_preserve_description_line_breaks(tmp_path):
    """Wrap long description lines without joining adjacent ones."""
    config = tmp_path / "pyproject.toml"
    config.write_text(
        "[tool.docformatter]\n"
        "wrap-descriptions = 46\n"
        "preserve-description-line-breaks = true\n",
        encoding="utf-8",
    )
    argv = ["docformatter", "--config", str(config), "-"]
    source = (
        "def example():\n"
        '    """Summarize the behavior.\n'
        "\n"
        "    This is a first sentence.\n"
        "    This is another long sentence, which should be wrapped independently.\n"
        "\n"
        "    Keep this paragraph separate.\n"
        '    """\n'
    )
    expected = source.replace(
        "which should be wrapped independently.",
        "which\n    should be wrapped independently.",
    )

    output = StringIO()
    _main(argv, output, StringIO(), StringIO(source))
    assert output.getvalue() == expected

    output = StringIO()
    _main(argv, output, StringIO(), StringIO(expected))
    assert output.getvalue() == expected
