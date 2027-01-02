# pylint: skip-file
# type: ignore
#
#       tests.test_configuration_functions.py is part of the docformatter project
#
# Copyright (C) 2012-2023 Steven Myint
# Copyright (C) 2023-2025 Doyle "weibullguy" Rowland
#
# Permission is hereby granted, free of charge, to any person obtaining
# a copy of this software and associated documentation files (the
# "Software"), to deal in the Software without restriction, including
# without limitation the rights to use, copy, modify, merge, publish,
# distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to
# the following conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS
# BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN
# ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
# CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
"""Module for testing docformatter's Configurater class."""

# Standard Library Imports
import io
import subprocess
import sys

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter import __main__ as main
from docformatter.configuration import Configurater

WRAP_72 = 72
WRAP_80 = 80
WRAP_88 = 88
ARGUMENT_ERROR = 2


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.7")
def test_do_read_toml_configuration():
    uut = Configurater([""])
    uut.config_file = "./tests/_data/pyproject.toml"
    expected = {
        "wrap-summaries": "79",
        "wrap-descriptions": "72",
        "blank": "False",
    }

    uut._do_read_toml_configuration()
    assert uut.flargs == expected, (
        f"\nFailed _do_read_toml_configuration:\n"
        f"Expected {expected}\n"
        f"Got {uut.flargs}"
    )


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.7")
@pytest.mark.parametrize(
    "config_file",
    [
        "./tests/_data/setup.cfg",
        "./tests/_data/tox.ini",
    ],
)
def test_do_read_parser_configuration(config_file):
    uut = Configurater([""])
    uut.config_file = config_file
    expected = {
        "blank": "False",
        "wrap-summaries": "79",
        "wrap-descriptions": "72",
    }

    uut._do_read_parser_configuration()
    assert uut.flargs == expected, (
        f"\nFailed _do_read_parser_configuration:\n"
        f"Expected {expected}\n"
        f"Got {uut.flargs}"
    )


@pytest.mark.integration
@pytest.mark.requirement("docformatter_11.7")
@pytest.mark.parametrize(
    "config_file",
    [
        "./tests/_data/pyproject.toml",
        "./tests/_data/setup.cfg",
        "./tests/_data/tox.ini",
    ],
)
def test_do_read_configuration_file(config_file):
    uut = Configurater([""])
    uut.config_file = config_file
    if config_file == "./tests/_data/pyproject.toml":
        expected = {
            "wrap-summaries": "79",
            "wrap-descriptions": "72",
            "blank": "false",
        }
    else:
        expected = {
            "blank": "False",
            "wrap-summaries": "79",
            "wrap-descriptions": "72",
        }

    uut._do_read_parser_configuration()
    assert uut.flargs == expected, (
        f"\nFailed _do_read_configuration_file:\n"
        f"Expected {expected}\n"
        f"Got {uut.flargs}"
    )


class TestConfigurater:
    """Class for testing configuration functions."""

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7")
    @pytest.mark.parametrize("explicit", [False, True])
    def test_dedicated_toml(self, tmp_path, monkeypatch, explicit):
        monkeypatch.chdir(tmp_path)
        (tmp_path / ".docformatter.toml").write_text(
            "[tool.docformatter]\nwrap-summaries = 43\n"
        )
        (tmp_path / "pyproject.toml").write_text(
            "[tool.docformatter]\nwrap-summaries = 71\n"
        )
        options = ["--config", "pyproject.toml"] if explicit else []
        config = Configurater(["docformatter", *options, "-"])
        config.do_parse_arguments()
        assert config.args.wrap_summaries == (71 if explicit else 43)

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.7")
    def test_initialize_configurator_with_default(self):
        """Return a Configurater() instance using default pyproject.toml."""
        argb = [
            "/path/to/docformatter",
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args_lst == argb
        assert uut.config_file == "./pyproject.toml"

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.7")
    def test_initialize_configurator_with_pyproject_toml(self):
        """Return a Configurater() instance loaded from a pyproject.toml."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            "./tests/_data/pyproject.toml",
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.check
        assert not uut.args.in_place
        assert uut.args_lst == argb
        assert uut.config_file == "./tests/_data/pyproject.toml"
        assert uut.configuration_file_lst == [
            ".docformatter.toml",
            "pyproject.toml",
            "setup.cfg",
            "tox.ini",
        ]
        assert uut.flargs == {
            "wrap-summaries": "79",
            "wrap-descriptions": "72",
            "blank": "False",
        }

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.7")
    def test_initialize_configurator_with_setup_cfg(self):
        """Return docformatter configuration loaded from a setup.cfg file."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            "./tests/_data/setup.cfg",
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.config_file == "./tests/_data/setup.cfg"
        assert uut.flargs == {
            "blank": "False",
            "wrap-summaries": "79",
            "wrap-descriptions": "72",
        }

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.7")
    def test_initialize_configurator_with_tox_ini(self):
        """Return docformatter configuration loaded from a tox.ini file."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            "./tests/_data/tox.ini",
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.config_file == "./tests/_data/tox.ini"
        assert uut.flargs == {
            "blank": "False",
            "wrap-summaries": "79",
            "wrap-descriptions": "72",
        }

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.7")
    def test_unsupported_config_file(self):
        """Return empty configuration dict when file is unsupported."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            "./tests/conf.py",
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.config_file == "./tests/conf.py"
        assert uut.flargs == {}

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.7.1")
    def test_cli_override_config_file(self):
        """Command line arguments override configuration file options."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            "./tests/_data/tox.ini",
            "--make-summary-multi-line",
            "--blank",
            "--wrap-summaries",
            "88",
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.config_file == "./tests/_data/tox.ini"
        assert uut.flargs == {
            "blank": "False",
            "wrap-summaries": "79",
            "wrap-descriptions": "72",
        }
        assert not uut.args.in_place
        assert uut.args.check
        assert not uut.args.recursive
        assert uut.args.exclude is None
        assert uut.args.wrap_summaries == WRAP_88
        assert uut.args.wrap_descriptions == WRAP_72
        assert not uut.args.black
        assert uut.args.post_description_blank
        assert not uut.args.pre_summary_newline
        assert not uut.args.pre_summary_space
        assert uut.args.make_summary_multi_line
        assert not uut.args.force_wrap
        assert uut.args.line_range is None
        assert uut.args.length_range is None
        assert not uut.args.non_strict

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.4")
    def test_only_format_in_line_range(self, capsys):
        """Only format docstrings in line range."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--range",
            "1",
            "3",
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.line_range == [1, 3]

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.4")
    def test_low_line_range_is_zero(self, capsys):
        """Raise parser error if the first value for the range is zero."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--range",
            "0",
            "10",
            "",
        ]

        uut = Configurater(argb)
        with pytest.raises(SystemExit):
            uut.do_parse_arguments()

        out, err = capsys.readouterr()
        assert out == ""
        assert "--range must be positive numbers" in err

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.4")
    def test_low_line_range_greater_than_high_line_range(self, capsys):
        """Raise parser error if first value for range > than second."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--range",
            "10",
            "1",
            "",
        ]

        uut = Configurater(argb)
        with pytest.raises(SystemExit):
            uut.do_parse_arguments()

        out, err = capsys.readouterr()
        assert out == ""
        assert (
            "First value of --range should be less than or equal to the second" in err
        )

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.3")
    def test_only_format_in_length_range(self, capsys):
        """Only format docstrings in length range."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--docstring-length",
            "25",
            "55",
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.length_range == [25, 55]

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.3")
    def test_low_length_range_is_zero(self, capsys):
        """Raise parser error if the first value for the length range = 0."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--docstring-length",
            "0",
            "10",
            "",
        ]

        uut = Configurater(argb)
        with pytest.raises(SystemExit):
            uut.do_parse_arguments()

        out, err = capsys.readouterr()
        assert out == ""
        assert "--docstring-length must be positive numbers" in err

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.3")
    def test_low_length_range_greater_than_high_length_range(self, capsys):
        """Raise parser error if first value for range > second value."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--docstring-length",
            "55",
            "25",
            "",
        ]

        uut = Configurater(argb)
        with pytest.raises(SystemExit):
            uut.do_parse_arguments()

        out, err = capsys.readouterr()
        assert out == ""
        assert (
            "First value of --docstring-length should be less than or equal "
            "to the second" in err
        )

    @pytest.mark.integration
    @pytest.mark.requirement(
        "docformatter_10.5.1",
        "docformatter_10.5.2",
        "docformatter_10.5.3",
    )
    @pytest.mark.parametrize(
        "config",
        [
            """\
[tool.docformatter]
"""
        ],
    )
    def test_black_defaults(
        self,
        temporary_pyproject_toml,
        config,
    ):
        """Black line length defaults to 88 and pre-summary-space to True."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--black",
            "--config",
            temporary_pyproject_toml,
            "",
        ]
        uut = Configurater(argb)
        uut.do_parse_arguments()
        assert uut.args.black
        assert uut.args.pre_summary_space
        assert uut.args.wrap_summaries == WRAP_88
        assert uut.args.wrap_descriptions == WRAP_88

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_10.5", "docformatter_11.7")
    @pytest.mark.parametrize(
        "config",
        [
            """\
[tool.docformatter]
black = true
wrap-summaries = 80
    """
        ],
    )
    def test_black_from_pyproject(
        self,
        temporary_pyproject_toml,
        config,
    ):
        """Test black setting via pyproject.toml."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            temporary_pyproject_toml,
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.black
        assert uut.args.pre_summary_space
        assert uut.args.wrap_summaries == WRAP_80
        assert uut.args.wrap_descriptions == WRAP_88
        assert uut.flargs == {
            "black": "True",
            "wrap-summaries": "80",
        }

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_10.5", "docformatter_11.7")
    @pytest.mark.parametrize(
        "config",
        [
            """\
[docformatter]
black = True
wrap-descriptions = 80
"""
        ],
    )
    def test_black_from_setup_cfg(
        self,
        temporary_setup_cfg,
        config,
    ):
        """Read black config from setup.cfg."""
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            temporary_setup_cfg,
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.black
        assert uut.args.pre_summary_space
        assert uut.args.wrap_summaries == WRAP_88
        assert uut.args.wrap_descriptions == WRAP_80
        assert uut.flargs == {
            "black": "True",
            "wrap-descriptions": "80",
        }

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.5", "docformatter_11.7")
    @pytest.mark.parametrize(
        "config",
        [
            """\
[tool.docformatter]
check = true
diff = true
recursive = true
exclude = ["src/", "tests/"]
"""
        ],
    )
    def test_exclude_from_pyproject_toml(
        self,
        temporary_pyproject_toml,
        config,
    ):
        """Read exclude list from pyproject.toml.

        See issue #120.
        """
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            temporary_pyproject_toml,
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.check
        assert not uut.args.in_place
        assert uut.args_lst == argb
        assert uut.config_file == temporary_pyproject_toml
        assert uut.flargs == {
            "recursive": "True",
            "check": "True",
            "diff": "True",
            "exclude": ["src/", "tests/"],
        }

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_11.5", "docformatter_11.7")
    @pytest.mark.parametrize(
        "config",
        [
            """\
[docformatter]
check = true
diff = true
recursive = true
exclude = ["src/", "tests/"]
"""
        ],
    )
    def test_exclude_from_setup_cfg(
        self,
        temporary_setup_cfg,
        config,
    ):
        """Read exclude list from setup.cfg.

        See issue #120.
        """
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            temporary_setup_cfg,
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.check
        assert not uut.args.in_place
        assert uut.args_lst == argb
        assert uut.config_file == temporary_setup_cfg
        assert uut.flargs == {
            "recursive": "true",
            "check": "true",
            "diff": "true",
            "exclude": '["src/", "tests/"]',
        }

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_4.5.2.2")
    def test_non_capitalize_words(self, capsys):
        """Read list of words not to capitalize.

        See issue #193.
        """
        argb = [
            "/path/to/docformatter",
            "-n",
            "qBittorrent",
            "eBay",
            "iPad",
            "-c",
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.non_cap == ["qBittorrent", "eBay", "iPad"]

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_4.5.2.2", "docformatter_11.7")
    @pytest.mark.parametrize(
        "config",
        [
            """\
[tool.docformatter]
check = true
diff = true
recursive = true
non-cap = ["qBittorrent", "iPad", "iOS", "eBay"]
"""
        ],
    )
    def test_non_cap_from_pyproject_toml(
        self,
        temporary_pyproject_toml,
        config,
    ):
        """Read list of words not to capitalize from pyproject.toml.

        See issue #193.
        """
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            temporary_pyproject_toml,
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.check
        assert not uut.args.in_place
        assert uut.args_lst == argb
        assert uut.config_file == temporary_pyproject_toml
        assert uut.flargs == {
            "recursive": "True",
            "check": "True",
            "diff": "True",
            "non-cap": ["qBittorrent", "iPad", "iOS", "eBay"],
        }

    @pytest.mark.integration
    @pytest.mark.requirement("docformatter_4.5.2.2", "docformatter_11.7")
    @pytest.mark.parametrize(
        "config",
        [
            """\
[docformatter]
check = true
diff = true
recursive = true
non-cap = ["qBittorrent", "iPad", "iOS", "eBay"]
"""
        ],
    )
    def test_non_cap_from_setup_cfg(
        self,
        temporary_setup_cfg,
        config,
    ):
        """Read list of words not to capitalize from setup.cfg.

        See issue #193.
        """
        argb = [
            "/path/to/docformatter",
            "-c",
            "--config",
            temporary_setup_cfg,
            "",
        ]

        uut = Configurater(argb)
        uut.do_parse_arguments()

        assert uut.args.check
        assert not uut.args.in_place
        assert uut.args_lst == argb
        assert uut.config_file == temporary_setup_cfg
        assert uut.flargs == {
            "recursive": "true",
            "check": "true",
            "diff": "true",
            "non-cap": '["qBittorrent", "iPad", "iOS", "eBay"]',
        }
class TestMissingTomlSupport:
    """Class for testing behaviour when no TOML parser is installed.

    On Python < 3.11 the tomli backport is an optional extra, so a plain
    ``pip install docformatter`` leaves docformatter unable to read
    pyproject.toml.  Issue #268 is that this happens without a word.
    """

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.3")
    def test_says_so_when_toml_support_is_missing(self, tmp_path, capsys):
        """Warn on stderr instead of silently dropping the settings."""
        # Third Party Imports
        import docformatter.configuration as configuration

        config_file = tmp_path / "pyproject.toml"
        config_file.write_text(
            '[tool.docformatter]\nwrap-summaries = "120"\n', encoding="utf-8"
        )

        saved = configuration.tomllib
        configuration.tomllib = None
        try:
            uut = Configurater(
                ["/path/to/docformatter", "--config", str(config_file), ""]
            )
            uut.do_parse_arguments()
        finally:
            configuration.tomllib = saved

        stderr = capsys.readouterr().err
        assert str(config_file) in stderr
        assert "tomli" in stderr
        # The settings are still dropped; that part is by design (#368).
        assert uut.args.wrap_summaries == 79

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.3")
    def test_stays_quiet_when_toml_support_is_present(self, tmp_path, capsys):
        """Say nothing on the happy path."""
        config_file = tmp_path / "pyproject.toml"
        config_file.write_text(
            '[tool.docformatter]\nwrap-summaries = "120"\n', encoding="utf-8"
        )

        uut = Configurater(["/path/to/docformatter", "--config", str(config_file), ""])
        uut.do_parse_arguments()

        assert capsys.readouterr().err == ""
        assert uut.args.wrap_summaries == 120
DEFAULT_ADORNS = r"[!\"#$%&'()*+,-./:;<=>?@[\]^_`{|}~]{4,}"


def _write_pyproject(directory, body):
    """Write a pyproject.toml holding a [tool.docformatter] section."""
    config_file = directory / "pyproject.toml"
    config_file.write_text("[tool.docformatter]\n" + body, encoding="utf-8")
    return str(config_file)


class TestRestSectionAdornsConfigKey:
    """Class for testing the rest-section-adorns configuration file key.

    The command line option is --rest-section-adorns and every other option
    is read from the configuration file under its hyphenated command line
    name.  docs/source/configuration.rst tells the user to set the
    ``rest-section-adorns`` option in the configuration file, so that
    spelling has to be the one that is honored.
    """

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_10.7.1.1", "docformatter_11.7")
    def test_hyphenated_key_is_honored(self, tmp_path):
        """Read the documented, hyphenated key from pyproject.toml."""
        config_file = _write_pyproject(tmp_path, 'rest-section-adorns = "[!]{4,}"\n')

        uut = Configurater(["/path/to/docformatter", "--config", config_file, ""])
        uut.do_parse_arguments()

        assert uut.flargs["rest-section-adorns"] == "[!]{4,}"
        assert uut.args.rest_section_adorns == "[!]{4,}"

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_10.7.1.1", "docformatter_11.7")
    def test_underscored_key_is_still_honored(self, tmp_path):
        """Keep reading the undocumented, underscored key."""
        config_file = _write_pyproject(tmp_path, 'rest_section_adorns = "[@]{4,}"\n')

        uut = Configurater(["/path/to/docformatter", "--config", config_file, ""])
        uut.do_parse_arguments()

        assert uut.args.rest_section_adorns == "[@]{4,}"

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_10.7.1.1", "docformatter_11.7")
    def test_hyphenated_key_wins_over_underscored_key(self, tmp_path):
        """Prefer the documented spelling when a file carries both."""
        config_file = _write_pyproject(
            tmp_path,
            'rest-section-adorns = "[!]{4,}"\nrest_section_adorns = "[@]{4,}"\n',
        )

        uut = Configurater(["/path/to/docformatter", "--config", config_file, ""])
        uut.do_parse_arguments()

        assert uut.args.rest_section_adorns == "[!]{4,}"

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_10.7.1.1")
    def test_default_is_used_when_key_is_absent(self, tmp_path):
        """Fall back to the default adornment regex."""
        config_file = _write_pyproject(tmp_path, 'wrap-summaries = "79"\n')

        uut = Configurater(["/path/to/docformatter", "--config", config_file, ""])
        uut.do_parse_arguments()

        assert uut.args.rest_section_adorns == DEFAULT_ADORNS

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7")
    @pytest.mark.parametrize("filename", ["setup.cfg", "tox.ini"])
    @pytest.mark.parametrize(
        "value,expected",
        [
            ("[!%&]+", "[!%&]+"),
            ("[!%%&]+", "[!%&]+"),
            ("[%(mark)s%&]+", "[!%&]+"),
        ],
        ids=["literal", "escaped", "reference"],
    )
    def test_ini_percent_in_rest_section_adorns(
        self, tmp_path, filename, value, expected
    ):
        """Keep a literal percent sign in an INI option other than a list."""
        config_file = tmp_path / filename
        config_file.write_text(
            "[docformatter]\nmark = !\n" + f"rest-section-adorns = {value}\n",
            encoding="utf-8",
        )

        uut = Configurater(["docformatter", "--config", str(config_file), "file.py"])
        uut.do_parse_arguments()

        assert uut.args.rest_section_adorns == expected

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.1")
    def test_command_line_overrides_the_configuration_file(self, tmp_path):
        """Let --rest-section-adorns beat the configuration file."""
        config_file = _write_pyproject(tmp_path, 'rest-section-adorns = "[!]{4,}"\n')

        uut = Configurater(
            [
                "/path/to/docformatter",
                "--config",
                config_file,
                "--rest-section-adorns",
                "[~]{4,}",
                "",
            ]
        )
        uut.do_parse_arguments()

        assert uut.args.rest_section_adorns == "[~]{4,}"

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_10.7.1.1")
    def test_invalid_regex_is_an_error(self, capsys):
        """Report an invalid regex as a command line error."""
        uut = Configurater(
            ["/path/to/docformatter", "--rest-section-adorns", "[=", "file.py"]
        )

        with pytest.raises(SystemExit) as error:
            uut.do_parse_arguments()

        assert error.value.code == 2
        assert (
            "--rest-section-adorns: invalid regular expression"
            in capsys.readouterr().err
        )


# filename, configuration body, and the flargs each file type produces.
CONFIG_FILE_TYPES = [
    ("pyproject.toml", "[tool.docformatter]\n{options}\n", {"blank": "True"}),
    ("setup.cfg", "[docformatter]\n{options}\n", {"blank": "true"}),
    ("tox.ini", "[docformatter]\n{options}\n", {"blank": "true"}),
]

CONFIG_CASES = pytest.mark.parametrize(
    "filename,body,expected", CONFIG_FILE_TYPES, ids=["pyproject", "setup-cfg", "tox"]
)

CONFIG_ARGUMENTS = pytest.mark.parametrize(
    "config_arguments",
    [lambda path: ["--config", path], lambda path: [f"--config={path}"]],
    ids=["separate", "equals"],
)

SOURCE = 'def f():\n    """Summary.\n\n    Description text.\n    """\n    return 1\n'
BLANK_SOURCE = (
    'def f():\n    """Summary.\n\n    Description text.\n\n    """\n    return 1\n'
)


def _run_docformatter(arguments, directory):
    """Run docformatter in a subprocess and return the completed process."""
    return subprocess.run(
        [sys.executable, "-m", "docformatter", *arguments],
        cwd=str(directory),
        capture_output=True,
        text=True,
    )


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.7.3")
@pytest.mark.parametrize("filename", ["pyproject.toml", "setup.cfg", "tox.ini"])
def test_invalid_config_encoding(tmp_path, monkeypatch, filename):
    """Report undecodable configuration files without a traceback."""
    monkeypatch.setenv("PYTHONUTF8", "1")
    (tmp_path / filename).write_bytes(b"# caf\xe9\n")
    source = tmp_path / "example.py"
    source.write_bytes(b'"""summary"""\n')

    result = _run_docformatter(
        ["--config", filename, "--in-place", source.name], tmp_path
    )

    assert result.returncode == ARGUMENT_ERROR
    assert filename in result.stderr
    assert "Traceback" not in result.stderr
    assert source.read_bytes() == b'"""summary"""\n'


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.7.1")
@pytest.mark.parametrize(
    "configured_mode, cli_mode",
    [("check", "--in-place"), ("in-place", "--check")],
)
def test_cli_mode_overrides_configured_mode(tmp_path, configured_mode, cli_mode):
    """Only the explicitly selected mode is active when the config sets its opposite."""
    config_file = tmp_path / "setup.cfg"
    config_file.write_text(
        f"[docformatter]\n{configured_mode} = true\n", encoding="utf-8"
    )

    config = Configurater(
        ["docformatter", "--config", str(config_file), cli_mode, "file.py"]
    )
    config.do_parse_arguments()

    assert config.args.in_place == (cli_mode == "--in-place")
    assert config.args.check == (cli_mode == "--check")


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.8")
@pytest.mark.parametrize(
    "flags, expected_code, expected_out, expected_err",
    [
        ([], None, '"""Hello."""\n', ""),
        (["--check"], 3, "", "-\n"),
    ],
    ids=["format", "explicit-check"],
)
def test_configured_check_with_standard_in(
    tmp_path, monkeypatch, flags, expected_code, expected_out, expected_err
):
    """Only enable check mode on standard input when explicitly requested."""
    (tmp_path / "pyproject.toml").write_text(
        "[tool.docformatter]\ncheck = true\n", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)
    stdout = io.StringIO()
    stderr = io.StringIO()

    result = main._main(
        argv=["docformatter", *flags, "-"],
        standard_out=stdout,
        standard_error=stderr,
        standard_in=io.StringIO('"""hello"""\n'),
    )

    assert result == expected_code
    assert stdout.getvalue() == expected_out
    assert stderr.getvalue() == expected_err


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.8")
def test_configured_in_place_formats_standard_in(tmp_path, monkeypatch):
    """Standard in is formatted when only the config file sets in-place."""
    (tmp_path / "setup.cfg").write_text(
        "[docformatter]\nin-place = true\n", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)
    standard_out = io.StringIO()

    result = main._main(
        argv=["docformatter", "-"],
        standard_out=standard_out,
        standard_error=io.StringIO(),
        standard_in=io.StringIO('def f():\n    """   Hello.   """\n'),
    )

    assert result is None
    assert standard_out.getvalue() == 'def f():\n    """Hello."""\n'


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.8")
def test_explicit_in_place_with_standard_in_is_an_error(tmp_path, monkeypatch, capsys):
    """An explicit --in-place with standard in is still an error."""
    (tmp_path / "setup.cfg").write_text(
        "[docformatter]\nin-place = true\n", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit) as excinfo:
        main._main(
            argv=["docformatter", "--in-place", "-"],
            standard_out=io.StringIO(),
            standard_error=io.StringIO(),
            standard_in=io.StringIO('def f():\n    """   Hello.   """\n'),
        )

    assert excinfo.value.code == 2
    assert "--in-place cannot be used with standard input" in capsys.readouterr().err


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.8")
def test_configured_recursive_formats_standard_in(tmp_path, monkeypatch):
    """Standard in is formatted when only the config file sets recursive."""
    (tmp_path / "setup.cfg").write_text(
        "[docformatter]\nrecursive = true\n", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)
    standard_out = io.StringIO()

    result = main._main(
        argv=["docformatter", "-"],
        standard_out=standard_out,
        standard_error=io.StringIO(),
        standard_in=io.StringIO('def f():\n    """   Hello.   """\n'),
    )

    assert result is None
    assert standard_out.getvalue() == 'def f():\n    """Hello."""\n'


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.8")
def test_explicit_recursive_with_standard_in_is_an_error(tmp_path, monkeypatch, capsys):
    """An explicit --recursive with standard in is still an error."""
    (tmp_path / "setup.cfg").write_text(
        "[docformatter]\nrecursive = true\n", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit) as excinfo:
        main._main(
            argv=["docformatter", "--recursive", "-"],
            standard_out=io.StringIO(),
            standard_error=io.StringIO(),
            standard_in=io.StringIO('def f():\n    """   Hello.   """\n'),
        )

    assert excinfo.value.code == 2
    assert "--recursive cannot be used with standard input" in capsys.readouterr().err


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.6", "docformatter_11.7")
def test_configured_recursive_is_kept_for_files(tmp_path):
    """A recursive mode set in the config file still applies to file arguments."""
    config_file = tmp_path / "setup.cfg"
    config_file.write_text("[docformatter]\nrecursive = true\n", encoding="utf-8")

    config = Configurater(["docformatter", "--config", str(config_file), "src"])
    config.do_parse_arguments()

    assert config.args.recursive


class TestConfigArgument:
    """Class for testing the two --config spellings accepted by argparse."""

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.2")
    @CONFIG_CASES
    @CONFIG_ARGUMENTS
    def test_supported_file_is_read(
        self, tmp_path, filename, body, expected, config_arguments
    ):
        """Read a supported file given as --config PATH or --config=PATH."""
        config_file = tmp_path / filename
        config_file.write_text(body.format(options="blank = true"), encoding="utf-8")

        uut = Configurater(
            ["/path/to/docformatter", *config_arguments(str(config_file)), ""]
        )
        uut.do_parse_arguments()

        assert uut.config_file == str(config_file)
        assert uut.flargs == expected
        assert uut.args.post_description_blank

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.2")
    @CONFIG_ARGUMENTS
    def test_explicit_path_wins_over_autodiscovery(
        self, tmp_path, monkeypatch, config_arguments
    ):
        """Use the requested file when the directory holds a different one."""
        monkeypatch.chdir(tmp_path)
        (tmp_path / "setup.cfg").write_text(
            "[docformatter]\nwrap-summaries = 120\n", encoding="utf-8"
        )
        requested = tmp_path / "requested" / "pyproject.toml"
        requested.parent.mkdir()
        requested.write_text(
            "[tool.docformatter]\nwrap-summaries = 70\n", encoding="utf-8"
        )
        # Autodiscovery in the working directory would pick this file instead.
        (tmp_path / "pyproject.toml").write_text(
            "[tool.docformatter]\nwrap-summaries = 120\n", encoding="utf-8"
        )

        uut = Configurater(
            [
                "/path/to/docformatter",
                *config_arguments(str(requested)),
                "",
            ]
        )
        uut.do_parse_arguments()

        assert uut.config_file == str(requested)
        assert uut.args.wrap_summaries == 70

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.2")
    @CONFIG_ARGUMENTS
    def test_unsupported_file_is_still_ignored(self, tmp_path, config_arguments):
        """Keep ignoring files outside the documented set of names."""
        config_file = tmp_path / "custom.toml"
        config_file.write_text("[tool.docformatter]\nblank = true\n", encoding="utf-8")

        uut = Configurater(
            ["/path/to/docformatter", *config_arguments(str(config_file)), ""]
        )
        uut.do_parse_arguments()

        assert uut.config_file == str(config_file)
        assert uut.flargs == {}
        assert not uut.args.post_description_blank

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.3")
    @CONFIG_ARGUMENTS
    def test_nonexistent_config_file(self, tmp_path, config_arguments, capsys):
        """Reject an explicit missing config before changing the input file."""
        config_file = tmp_path / "pyproject.toml"
        source = tmp_path / "example.py"
        original = '"""hello world"""\n'
        source.write_text(original, encoding="utf-8")
        args = [
            "docformatter",
            "--in-place",
            *config_arguments(str(config_file)),
            str(source),
        ]

        with pytest.raises(SystemExit) as excinfo:
            main._main(args, sys.stdout, sys.stderr, sys.stdin)

        assert excinfo.value.code == 2
        assert str(config_file) in capsys.readouterr().err
        assert source.read_text(encoding="utf-8") == original

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.3")
    @pytest.mark.parametrize(
        "filename, contents",
        [
            ("pyproject.toml", "[tool.docformatter]\nblank =\n"),
            ("setup.cfg", "[docformatter\nblank = true\n"),
            ("tox.ini", "[docformatter]\nexclude = %(missing)s\n"),
        ],
    )
    def test_invalid_config_syntax(self, tmp_path, capsys, filename, contents):
        """Report the offending file without a parser traceback."""
        config_file = tmp_path / filename
        config_file.write_text(contents, encoding="utf-8")

        with pytest.raises(SystemExit) as excinfo:
            Configurater(["docformatter", "--config", str(config_file), "example.py"])

        assert excinfo.value.code == ARGUMENT_ERROR
        assert str(config_file) in capsys.readouterr().err

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.3")
    @pytest.mark.parametrize(
        "contents, section",
        [
            ("tool = false", "tool"),
            ("[tool]\ndocformatter = true", "tool.docformatter"),
            ("[[tool.docformatter]]\nblank = true", "tool.docformatter"),
        ],
    )
    def test_invalid_toml_section(self, tmp_path, capsys, contents, section):
        """Report a non-table section as a configuration error."""
        config_file = tmp_path / "pyproject.toml"
        config_file.write_text(contents, encoding="utf-8")

        with pytest.raises(SystemExit) as excinfo:
            Configurater(["docformatter", "--config", str(config_file), "example.py"])

        assert excinfo.value.code == ARGUMENT_ERROR
        stderr = capsys.readouterr().err
        assert str(config_file) in stderr
        assert f"{section} must be a table" in stderr

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.3")
    def test_missing_config_path(self, capsys):
        """Report a trailing --config as a command line error."""
        with pytest.raises(SystemExit) as excinfo:
            uut = Configurater(["docformatter", "example.py", "--config"])
            uut.do_parse_arguments()

        assert excinfo.value.code == 2
        assert "argument --config: expected one argument" in capsys.readouterr().err

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.2")
    def test_mixed_repeated_config_uses_the_last_value(self, tmp_path):
        """Load the same file argparse reports when --config is repeated."""
        first = tmp_path / "first" / "pyproject.toml"
        first.parent.mkdir()
        first.write_text("[tool.docformatter]\nwrap-summaries = 40\n", encoding="utf-8")
        second = tmp_path / "second" / "pyproject.toml"
        second.parent.mkdir()
        second.write_text("[tool.docformatter]\nblank = true\n", encoding="utf-8")

        uut = Configurater(
            [
                "/path/to/docformatter",
                f"--config={first}",
                "--config",
                str(second),
                "",
            ]
        )
        uut.do_parse_arguments()

        assert uut.args.config == str(second)
        assert uut.config_file == str(second)
        assert uut.flargs == {"blank": "True"}

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.2")
    def test_stops_at_end_of_options(self, tmp_path):
        """Ignore --config looking tokens that argparse treats as file names."""
        requested = tmp_path / "pyproject.toml"
        requested.write_text("[tool.docformatter]\nblank = true\n", encoding="utf-8")
        decoy = tmp_path / "--config=decoy.toml"
        decoy.write_text("[tool.docformatter]\nwrap-summaries = 40\n", encoding="utf-8")

        uut = Configurater(
            [
                "/path/to/docformatter",
                f"--config={requested}",
                "--",
                "--config=decoy.toml",
            ]
        )
        uut.do_parse_arguments()

        assert uut.config_file == str(requested)
        assert uut.flargs == {"blank": "True"}

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.2")
    def test_program_name_is_not_read_as_the_argument(self, tmp_path, monkeypatch):
        """Start scanning after the program name argparse would ignore."""
        monkeypatch.chdir(tmp_path)
        (tmp_path / "pyproject.toml").write_text(
            "[tool.docformatter]\nblank = true\n", encoding="utf-8"
        )
        uut = Configurater(["--config=sample.toml", "file.py"])
        uut.do_parse_arguments()

        assert uut.config_file == "./pyproject.toml"
        assert uut.args.post_description_blank

    @pytest.mark.system
    @pytest.mark.requirement("docformatter_11.7.2")
    @CONFIG_CASES
    @CONFIG_ARGUMENTS
    def test_supported_file_is_applied_by_the_command(
        self, tmp_path, filename, body, expected, config_arguments
    ):
        """Apply the settings through the real command line."""
        (tmp_path / filename).write_text(
            body.format(options="blank = true"), encoding="utf-8"
        )
        (tmp_path / "target.py").write_text(SOURCE, encoding="utf-8")

        result = _run_docformatter(
            [*config_arguments(filename), "--in-place", "target.py"], tmp_path
        )

        assert result.returncode == 3, result.stderr
        assert (tmp_path / "target.py").read_text(encoding="utf-8") == BLANK_SOURCE

    @pytest.mark.system
    @pytest.mark.requirement("docformatter_11.7.2")
    def test_explicit_path_beats_directory_file_on_the_command_line(self, tmp_path):
        """Prefer the requested file over the directory one end to end."""
        (tmp_path / "pyproject.toml").write_text(
            "[tool.docformatter]\nblank = false\n", encoding="utf-8"
        )
        requested = tmp_path / "requested" / "pyproject.toml"
        requested.parent.mkdir()
        requested.write_text("[tool.docformatter]\nblank = true\n", encoding="utf-8")
        (tmp_path / "target.py").write_text(SOURCE, encoding="utf-8")

        result = _run_docformatter(
            [f"--config={requested}", "--in-place", "target.py"], tmp_path
        )

        assert result.returncode == 3, result.stderr
        assert (tmp_path / "target.py").read_text(encoding="utf-8") == BLANK_SOURCE


# INI values for a list option, and the list the command line would produce.
INI_LIST_VALUES = pytest.mark.parametrize(
    "value,expected",
    [
        ('["src/", "tests/"]', ["src/", "tests/"]),
        ("build", ["build"]),
        ("build dist", ["build", "dist"]),
        ("\n    build\n    dist", ["build", "dist"]),
    ],
    ids=["bracketed", "single", "spaced", "multiline"],
)


class TestListOptionsFromConfigFile:
    """Class for testing list options read from a configuration file."""

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7")
    @pytest.mark.parametrize("filename", ["setup.cfg", "tox.ini"])
    @INI_LIST_VALUES
    def test_ini_list_options_are_lists(self, tmp_path, filename, value, expected):
        """Read exclude and non-cap from an INI file as lists, not strings."""
        config_file = tmp_path / filename
        config_file.write_text(
            f"[docformatter]\nexclude = {value}\nnon-cap = {value}\n",
            encoding="utf-8",
        )

        uut = Configurater(["/path/to/docformatter", "--config", str(config_file), ""])
        uut.do_parse_arguments()

        assert uut.args.exclude == expected
        assert uut.args.non_cap == expected

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7")
    @pytest.mark.parametrize("filename", ["setup.cfg", "tox.ini"])
    def test_ini_percent_in_list_options(self, tmp_path, filename):
        """Keep literal percent signs alongside INI escapes and substitutions."""
        config_file = tmp_path / filename
        config_file.write_text(
            "[docformatter]\n"
            "base = build\n"
            'exclude = ["100%-done", "%(base)s", "50%%"]\n'
            "non-cap = 100%-done %(base)s 50%%\n",
            encoding="utf-8",
        )

        uut = Configurater(["docformatter", "--config", str(config_file), "file.py"])
        uut.do_parse_arguments()

        assert uut.args.exclude == ["100%-done", "build", "50%"]
        assert uut.args.non_cap == ["100%-done", "build", "50%"]

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7")
    @pytest.mark.parametrize("filename", ["setup.cfg", "tox.ini"])
    @pytest.mark.parametrize("key", ["dir%name", "%%"])
    def test_ini_percent_in_interpolation_keys(self, tmp_path, filename, key):
        """Preserve percent signs in option names referenced by list values."""
        config_file = tmp_path / filename
        config_file.write_text(
            "[DEFAULT]\n"
            f"{key} = build\n"
            "dir%%name = dist\n"
            "[docformatter]\n"
            f"exclude = %({key})s\n"
            f"non-cap = 100%-done %({key})s\n",
            encoding="utf-8",
        )

        uut = Configurater(["docformatter", "--config", str(config_file), "file.py"])
        uut.do_parse_arguments()

        assert uut.args.exclude == ["build"]
        assert uut.args.non_cap == ["100%-done", "build"]

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7")
    @pytest.mark.parametrize(
        "value,expected",
        [('"build"', ["build"]), ('["build", "dist"]', ["build", "dist"])],
        ids=["string", "array"],
    )
    def test_toml_list_options_are_lists(self, tmp_path, value, expected):
        """Read exclude and non-cap from pyproject.toml as lists."""
        config_file = _write_pyproject(
            tmp_path, f"exclude = {value}\nnon-cap = {value}\n"
        )

        uut = Configurater(["/path/to/docformatter", "--config", config_file, ""])
        uut.do_parse_arguments()

        assert uut.args.exclude == expected
        assert uut.args.non_cap == expected

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7")
    @pytest.mark.parametrize("filename", ["setup.cfg", "tox.ini"])
    @pytest.mark.parametrize(
        "value",
        ["10 20", "10, 20", "[10, 20]"],
        ids=["spaced", "comma", "bracketed"],
    )
    def test_ini_int_pair_options_are_ints(self, tmp_path, filename, value):
        """Read range and docstring-length from an INI file as two ints."""
        config_file = tmp_path / filename
        config_file.write_text(
            f"[docformatter]\nrange = {value}\ndocstring-length = {value}\n",
            encoding="utf-8",
        )

        uut = Configurater(["/path/to/docformatter", "--config", str(config_file), ""])
        uut.do_parse_arguments()

        assert uut.args.line_range == [10, 20]
        assert uut.args.length_range == [10, 20]

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7")
    @pytest.mark.parametrize("value", ["[10, 20]", '"10 20"'], ids=["array", "string"])
    def test_toml_int_pair_options_are_ints(self, tmp_path, value):
        """Read range and docstring-length from pyproject.toml as two ints."""
        config_file = _write_pyproject(
            tmp_path, f"range = {value}\ndocstring-length = {value}\n"
        )

        uut = Configurater(["/path/to/docformatter", "--config", config_file, ""])
        uut.do_parse_arguments()

        assert uut.args.line_range == [10, 20]
        assert uut.args.length_range == [10, 20]

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.3")
    def test_ini_int_pair_option_needs_two_values(self, tmp_path, capsys):
        """Report a clean error when range holds a single value."""
        config_file = tmp_path / "setup.cfg"
        config_file.write_text("[docformatter]\nrange = 5\n", encoding="utf-8")

        uut = Configurater(["/path/to/docformatter", "--config", str(config_file), ""])
        with pytest.raises(SystemExit):
            uut.do_parse_arguments()

        assert "must be two integers" in capsys.readouterr().err

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.1")
    def test_cli_int_pair_overrides_config(self, tmp_path):
        """Let the command line range win over the configuration file."""
        config_file = tmp_path / "setup.cfg"
        config_file.write_text("[docformatter]\nrange = 10 20\n", encoding="utf-8")

        uut = Configurater(
            [
                "/path/to/docformatter",
                "--config",
                str(config_file),
                "--range",
                "1",
                "3",
                "",
            ]
        )
        uut.do_parse_arguments()

        assert uut.args.line_range == [1, 3]

    @pytest.mark.unit
    @pytest.mark.requirement("docformatter_11.7.3")
    @pytest.mark.parametrize(
        "option",
        ["wrap-summaries", "wrap-descriptions", "tab-width"],
    )
    @pytest.mark.parametrize(
        "value",
        ["79  # width", "", "x"],
        ids=["comment", "empty", "word"],
    )
    def test_ini_int_option_must_be_an_integer(self, tmp_path, capsys, option, value):
        """Report a clean error when an integer option is not an integer."""
        config_file = tmp_path / "setup.cfg"
        config_file.write_text(
            f"[docformatter]\n{option} = {value}\n", encoding="utf-8"
        )

        uut = Configurater(["/path/to/docformatter", "--config", str(config_file), ""])
        with pytest.raises(SystemExit) as exc:
            uut.do_parse_arguments()

        assert exc.value.code == 2
        assert (
            f"{option} in {config_file} must be an integer" in capsys.readouterr().err
        )

    @pytest.mark.system
    @pytest.mark.requirement("docformatter_11.5", "docformatter_11.7")
    def test_ini_exclude_skips_only_the_named_directory(self, tmp_path):
        """Check every file except those under the excluded directory."""
        (tmp_path / "setup.cfg").write_text(
            "[docformatter]\nexclude = build\n", encoding="utf-8"
        )
        for directory in ("build", "pkg"):
            (tmp_path / directory).mkdir()
            (tmp_path / directory / "module.py").write_text(SOURCE, encoding="utf-8")

        result = _run_docformatter(["--check", "--recursive", "--blank", "."], tmp_path)

        assert result.returncode == 3, result.stderr
        assert "pkg" in result.stderr
        assert "build" not in result.stderr


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.8.1")
def test_standard_in_with_byte_order_mark_is_formatted():
    """Standard in that starts with a byte order mark is formatted and keeps it."""
    standard_out = io.StringIO()

    main._main(
        argv=["docformatter", "-"],
        standard_out=standard_out,
        standard_error=io.StringIO(),
        standard_in=io.StringIO('\ufeffdef f():\n    """   Hello.   """\n'),
    )

    assert standard_out.getvalue() == '\ufeffdef f():\n    """Hello."""\n'


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.8.1")
def test_standard_in_is_read_with_its_declared_encoding():
    """Standard in is decoded and written back with its coding comment."""
    source = '# -*- coding: latin-1 -*-\ndef f():\n    """   Caf\xe9.   """\n'
    standard_out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")

    main._main(
        argv=["docformatter", "-"],
        standard_out=standard_out,
        standard_error=io.StringIO(),
        standard_in=io.TextIOWrapper(
            io.BytesIO(source.encode("latin-1")), encoding="utf-8"
        ),
    )

    expected = '# -*- coding: latin-1 -*-\ndef f():\n    """Caf\xe9."""\n'
    assert standard_out.buffer.getvalue() == expected.encode("latin-1")
