#!/usr/bin/env python
#
#       docformatter.configuration.py is part of the docformatter project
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
"""This module provides docformatter's Configurater class."""

# Standard Library Imports
import argparse
import ast
import os
import re
import sys
from configparser import ConfigParser
from configparser import Error as ConfigParserError
from typing import Dict, List, Sequence, Union

try:
    if sys.version_info >= (3, 11):
        # Standard Library Imports
        import tomllib
    else:
        # Third Party Imports
        import tomli as tomllib
except ImportError:
    # Neither the stdlib tomllib (Python < 3.11) nor the tomli backport is
    # available; TOML configuration files are skipped in that case. See #368.
    tomllib = None  # type: ignore[assignment]

# docformatter Package Imports
from docformatter import __pkginfo__
from docformatter.constants import DEFAULT_REST_SECTION_ADORNS


class Configurater:
    """Read and store all the docformatter configuration information."""

    parser: argparse.ArgumentParser = argparse.ArgumentParser()
    """Parser object."""

    flargs: Dict[str, Union[bool, float, int, str]] = {}
    """Dictionary of configuration file arguments."""

    configuration_file_lst = [
        ".docformatter.toml",
        "pyproject.toml",
        "setup.cfg",
        "tox.ini",
    ]
    """List of supported configuration files."""

    args: argparse.Namespace = argparse.Namespace()

    def __init__(self, args: Union[Sequence[str], None]) -> None:
        """Initialize a Configurater class instance.

        Parameters
        ----------
        args : list
            Any command line arguments passed during invocation.
        """
        self.args_lst: Union[Sequence[str], None] = args
        self.config_file = ""
        self.parser = argparse.ArgumentParser(
            description=__doc__,
            prog="docformatter",
        )

        try:
            if self.args_lst is not None:
                self.config_file = self._do_find_config_argument(self.args_lst)
        except ValueError:
            for _configuration_file in self.configuration_file_lst:
                if os.path.isfile(_configuration_file):
                    self.config_file = f"./{_configuration_file}"
                    break

        if os.path.isfile(self.config_file):
            self._do_read_configuration_file()

    @staticmethod
    def _do_find_config_argument(args: Sequence[str]) -> str:
        """Return the last explicit config path before the end-of-options marker."""
        config_file = None
        options = args[1:]  # argparse ignores the program name.
        for _index, _arg in enumerate(options):
            if _arg == "--":
                break
            if _arg == "--config":
                if _index + 1 == len(options):
                    # Leave the missing path for argparse to report.
                    return ""
                config_file = str(options[_index + 1])
            elif _arg.startswith("--config="):
                config_file = _arg[len("--config=") :]

        if config_file is None:
            raise ValueError("No --config argument")

        return config_file

    def _do_get_list_option(self, option: str) -> Union[List[str], None]:
        """Return a list option from the configuration file as a list.

        INI files, and string values in TOML files, give a str.  Read a bracketed list
        such as ``["build", "dist"]`` as that list and anything else as names separated
        by whitespace or newlines.
        """
        value = self.flargs.get(option, None)
        if value is None or isinstance(value, list):
            return value

        value = str(value)
        try:
            names = ast.literal_eval(value)
        except (SyntaxError, ValueError):
            names = None

        if isinstance(names, list):
            return [str(name) for name in names]
        return value.split()

    def _do_get_int_pair_option(self, option: str) -> Union[List[int], None]:
        """Return a two integer option from the configuration file as a list.

        INI files, and string values in TOML files, give a str such as ``10 20`` or
        ``10, 20``.  argparse does not convert a list default, so read the value into
        exactly two integers here.
        """
        value = self._do_get_list_option(option)
        if value is None:
            return None

        text = " ".join(str(item) for item in value).replace(",", " ")
        try:
            numbers = [int(item) for item in text.split()]
        except ValueError:
            numbers = []
        if len(numbers) != 2:  # noqa: PLR2004
            self.parser.error(f"{option} in {self.config_file} must be two integers")
        return numbers

    def _do_get_int_option(self, option: str, default: int) -> int:
        """Return an integer option from the configuration file.

        INI files give a str such as ``79``.  argparse does not convert a default, so
        report a value that is not an integer here instead of raising.
        """
        value = self.flargs.get(option, default)
        try:
            return int(value)
        except (TypeError, ValueError):
            self.parser.error(f"{option} in {self.config_file} must be an integer")

    def do_parse_arguments(self) -> None:  # noqa: PLR0915
        """Parse configuration file and command line arguments."""
        changes = self.parser.add_mutually_exclusive_group()
        changes.add_argument(
            "-i",
            "--in-place",
            action="store_true",
            help="make changes to files instead of printing diffs",
        )
        changes.add_argument(
            "-c",
            "--check",
            action="store_true",
            help="only check and report incorrectly formatted files",
        )
        self.parser.add_argument(
            "-d",
            "--diff",
            action="store_true",
            default=str(self.flargs.get("diff", "false")).lower() == "true",
            help="when used with `--check` or `--in-place`, also what changes "
            "would be made",
        )
        self.parser.add_argument(
            "-r",
            "--recursive",
            action="store_true",
            help="drill down directories recursively",
        )
        self.parser.add_argument(
            "-e",
            "--exclude",
            nargs="*",
            default=self._do_get_list_option("exclude"),
            help="in recursive mode, exclude directories and files by names",
        )
        self.parser.add_argument(
            "-n",
            "--non-cap",
            action="store",
            nargs="*",
            default=self._do_get_list_option("non-cap"),
            help="list of words not to capitalize when they appear as the first word "
            "in the summary",
        )
        self.parser.add_argument(
            "--black",
            action="store_true",
            default=str(self.flargs.get("black", "false")).lower() == "true",
            help="make formatting compatible with standard black options "
            "(default: False)",
        )

        _cli_check = False
        _cli_in_place = False
        _cli_recursive = False
        if self.args_lst is not None:
            self.args = self.parser.parse_known_args(self.args_lst[1:])[0]
            _cli_check = self.args.check
            _cli_in_place = self.args.in_place
            _cli_recursive = self.args.recursive
            if not (self.args.in_place or self.args.check):
                self.parser.set_defaults(
                    in_place=str(self.flargs.get("in-place", False)).lower() == "true",
                    check=str(self.flargs.get("check", False)).lower() == "true",
                )
        self.parser.set_defaults(
            recursive=str(self.flargs.get("recursive", "false")).lower() == "true"
        )

        # Default black line length is 88, so use this when not specified
        # otherwise use PEP-8 defaults
        if self.args.black:
            _default_wrap_summaries = 88
            _default_wrap_descriptions = 88
            _default_pre_summary_space = "true"
        else:
            _default_wrap_summaries = 79
            _default_wrap_descriptions = 72
            _default_pre_summary_space = "false"

        self.parser.add_argument(
            "-s",
            "--style",
            default=self.flargs.get("style", "sphinx"),
            help="name of the docstring style to use when formatting "
            "parameter lists (default: sphinx)",
        )
        self.parser.add_argument(
            "--rest-section-adorns",
            type=str,
            dest="rest_section_adorns",
            default=self.flargs.get(
                "rest-section-adorns",
                self.flargs.get("rest_section_adorns", DEFAULT_REST_SECTION_ADORNS),
            ),
            help="regex for identifying reST section header adornments",
        )
        self.parser.add_argument(
            "--wrap-summaries",
            default=self._do_get_int_option("wrap-summaries", _default_wrap_summaries),
            type=int,
            metavar="length",
            help="wrap long summary lines at this length; "
            "set to 0 to disable wrapping (default: 79, 88 with --black "
            "option)",
        )
        self.parser.add_argument(
            "--wrap-descriptions",
            default=self._do_get_int_option(
                "wrap-descriptions", _default_wrap_descriptions
            ),
            type=int,
            metavar="length",
            help="wrap descriptions at this length; "
            "set to 0 to disable wrapping (default: 72, 88 with --black "
            "option)",
        )
        self.parser.add_argument(
            "--preserve-description-line-breaks",
            action="store_true",
            default=str(
                self.flargs.get("preserve-description-line-breaks", "false")
            ).lower()
            == "true",
            help="wrap plain description lines individually, "
            "keeping existing line breaks",
        )
        self.parser.add_argument(
            "--force-wrap",
            action="store_true",
            default=str(self.flargs.get("force-wrap", "false")).lower() == "true",
            help="force descriptions to be wrapped even if it may "
            "result in a mess (default: False)",
        )
        self.parser.add_argument(
            "--break-on-hyphens",
            action=argparse.BooleanOptionalAction,
            default=str(self.flargs.get("break-on-hyphens", "true")).lower() == "true",
            help="let wrapping break a line after a hyphen in a word "
            "(default: True)",
        )
        self.parser.add_argument(
            "--break-long-words",
            action=argparse.BooleanOptionalAction,
            default=str(self.flargs.get("break-long-words", "true")).lower() == "true",
            help="let wrapping split a word longer than the wrap length "
            "(default: True)",
        )
        self.parser.add_argument(
            "--tab-width",
            type=int,
            dest="tab_width",
            metavar="width",
            default=self._do_get_int_option("tab-width", 1),
            help="tabs in indentation are this many characters when "
            "wrapping lines (default: 1)",
        )
        self.parser.add_argument(
            "--blank",
            dest="post_description_blank",
            action="store_true",
            default=str(self.flargs.get("blank", "false")).lower() == "true",
            help="add a blank line between the description and the "
            "closing triple quotes (default: False)",
        )
        self.parser.add_argument(
            "--pre-summary-newline",
            action="store_true",
            default=str(self.flargs.get("pre-summary-newline", "false")).lower()
            == "true",
            help="add a newline before the summary of a multi-line docstring "
            "(default: False)",
        )
        self.parser.add_argument(
            "--pre-summary-space",
            action="store_true",
            default=str(
                self.flargs.get("pre-summary-space", _default_pre_summary_space)
            ).lower()
            == "true",
            help="add a space after the opening triple quotes (default: False)",
        )
        self.parser.add_argument(
            "--make-summary-multi-line",
            action="store_true",
            default=str(self.flargs.get("make-summary-multi-line", "false")).lower()
            == "true",
            help="add a newline before and after the summary of a one-line "
            "docstring (default: False)",
        )
        self.parser.add_argument(
            "--close-quotes-on-newline",
            action="store_true",
            default=str(self.flargs.get("close-quotes-on-newline", "false")).lower()
            == "true",
            help="place closing triple quotes on a new-line when a "
            "one-line docstring wraps to two or more lines "
            "(default: False)",
        )
        self.parser.add_argument(
            "--preserve-module-docstrings",
            action="store_true",
            default=str(self.flargs.get("preserve-module-docstrings", "false")).lower()
            == "true",
            help="preserve module docstrings while formatting other docstrings",
        )
        self.parser.add_argument(
            "--range",
            metavar="line",
            dest="line_range",
            default=self._do_get_int_pair_option("range"),
            type=int,
            nargs=2,
            help="apply docformatter to docstrings between these "
            "lines; line numbers are indexed at 1 (default: None)",
        )
        self.parser.add_argument(
            "--docstring-length",
            metavar="length",
            dest="length_range",
            default=self._do_get_int_pair_option("docstring-length"),
            type=int,
            nargs=2,
            help="apply docformatter to docstrings of given length range "
            "(default: None)",
        )
        self.parser.add_argument(
            "--non-strict",
            action="store_true",
            default=str(self.flargs.get("non-strict", "false")).lower() == "true",
            help="don't strictly follow reST syntax to identify lists (see "
            "issue #67) (default: False)",
        )
        self.parser.add_argument(
            "--config",
            default=self.config_file,
            help="path to file containing docformatter options",
        )
        self.parser.add_argument(
            "--version",
            action="version",
            version=f"%(prog)s {__pkginfo__.__version__}",
        )
        self.parser.add_argument(
            "files",
            nargs="+",
            help="files to format or '-' for standard in",
        )

        if self.args_lst is not None:
            self.args = self.parser.parse_args(self.args_lst[1:])
            config_name = os.path.basename(self.args.config)
            if config_name in self.configuration_file_lst and not os.path.isfile(
                self.args.config
            ):
                self.parser.error(f"--config: file not found: {self.args.config}")
            try:
                re.compile(self.args.rest_section_adorns)
            except re.error as error:
                self.parser.error(
                    f"--rest-section-adorns: invalid regular expression: {error}"
                )
            # Keep plain stdin formatting independent of configured check,
            # in-place, and recursive modes. Explicit CLI flags still apply.
            if "-" in self.args.files:
                if not _cli_check:
                    self.args.check = False
                if not _cli_in_place:
                    self.args.in_place = False
                if not _cli_recursive:
                    self.args.recursive = False

        self._do_validate_range_arguments()

    def _do_validate_range_arguments(self) -> None:
        """Validate the docstring line and length ranges."""
        if self.args.line_range:
            if self.args.line_range[0] <= 0:
                self.parser.error("--range must be positive numbers")
            if self.args.line_range[0] > self.args.line_range[1]:
                self.parser.error(
                    "First value of --range should be less than or equal "
                    "to the second"
                )

        if self.args.length_range:
            if self.args.length_range[0] <= 0:
                self.parser.error("--docstring-length must be positive numbers")
            if self.args.length_range[0] > self.args.length_range[1]:
                self.parser.error(
                    "First value of --docstring-length should be less "
                    "than or equal to the second"
                )

    def _do_read_configuration_file(self) -> None:
        """Read docformatter options from a configuration file."""
        argfile = os.path.basename(self.config_file)
        if argfile in (".docformatter.toml", "pyproject.toml"):
            self._do_read_toml_configuration()
        elif argfile in ("setup.cfg", "tox.ini"):
            try:
                self._do_read_parser_configuration()
            except (ConfigParserError, UnicodeDecodeError) as exc:
                self.parser.error(f"{self.config_file}: {exc}")

    def _do_read_toml_configuration(self) -> None:
        """Load configuration information from a *.toml file."""
        if tomllib is None:
            # tomli/tomllib is not installed (Python < 3.11 without the tomli
            # backport); skip reading TOML configuration rather than crashing
            # with a NameError, but say so instead of silently ignoring the
            # user's settings. See #268 and #368.
            print(
                f"docformatter: {self.config_file} was not read because TOML "
                "support is missing; on Python < 3.11 this needs the tomli "
                'package: pip install "docformatter[tomli]"',
                file=sys.stderr,
            )
            return
        with open(self.config_file, "rb") as f:
            try:
                config = tomllib.load(f)
            except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
                self.parser.error(f"{self.config_file}: {exc}")

        tool = config.get("tool", {})
        if not isinstance(tool, dict):
            self.parser.error(f"{self.config_file}: tool must be a table")

        result = tool.get("docformatter")
        if result is None:
            return
        if not isinstance(result, dict):
            self.parser.error(f"{self.config_file}: tool.docformatter must be a table")

        self.flargs = {
            k: v if isinstance(v, list) else str(v) for k, v in result.items()  # type: ignore
        }

    def _do_read_parser_configuration(self) -> None:
        """Load configuration information from a *.cfg or *.ini file."""
        config = ConfigParser()
        config.read(self.config_file)

        for _section in [
            "tool.docformatter",
            "tool:docformatter",
            "docformatter",
        ]:
            if _section in config.sections():
                # Keep lone % signs in any option as literal text, while %%
                # and complete %(key)s references keep their INI meaning.
                # Percent signs inside a key are part of its name.
                overrides = {}
                for option in config.options(_section):
                    value = config.get(_section, option, raw=True)
                    if "%" in value:
                        overrides[option] = re.sub(
                            r"%%|%\([^)]+\)s|%(?!\()",
                            lambda m: "%%" if m[0] == "%" else m[0],
                            value,
                        )

                # ConfigParser.set() rejects some valid keys, such as %(%%)s.
                self.flargs = dict(config.items(_section, vars=overrides))
