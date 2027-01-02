# pylint: skip-file
# type: ignore
#
#       tests.conftest.py is part of the docformatter project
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
"""docformatter test suite configuration file."""

# Standard Library Imports
import argparse
import csv
import os
import shutil
import subprocess
import sys
import tempfile

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter.constants import DEFAULT_REST_SECTION_ADORNS

# Root directory is up one because we're in tests/.
ROOT_DIRECTORY = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REQUIREMENTS_FILE = os.path.join(ROOT_DIRECTORY, "docs", "source", "requirements.rst")


def read_requirements():
    """Return the status of each requirement ID in requirements.rst."""
    with open(REQUIREMENTS_FILE, encoding="utf-8") as f:
        rows = [line.strip() for line in f if line.startswith("    ' ")]
    # Section headers in the table have no status.
    return {
        row[0].strip(): row[4].strip()
        for row in csv.reader(rows, quotechar="'", skipinitialspace=True)
        if len(row) == 5
    }


def pytest_addoption(parser):
    """Add the option to report which requirements have tests."""
    parser.addoption(
        "--requirements",
        action="store_true",
        help="list the implemented requirements that no collected test verifies",
    )


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    """Mark tests with the requirements in their TOML case, and check all IDs."""
    # The documentation may be missing when testing from a source archive.
    known = read_requirements() if os.path.isfile(REQUIREMENTS_FILE) else None
    verified = set()
    unknown = []
    for item in items:
        test_key = getattr(item, "callspec", None) and item.callspec.params.get(
            "test_key"
        )
        case = getattr(item.module, "TEST_STRINGS", {}).get(test_key, {})
        if "requirements" in case:
            item.add_marker(pytest.mark.requirement(*case["requirements"]))

        for mark in item.iter_markers("requirement"):
            verified.update(mark.args)
            if known is not None:
                unknown += [
                    f"{item.nodeid}: {requirement}"
                    for requirement in mark.args
                    if requirement not in known
                ]
    if unknown:
        raise pytest.UsageError(
            "requirement IDs that are not in requirements.rst:\n" + "\n".join(unknown)
        )
    config.untested_requirements = [
        requirement
        for requirement, status in (known or {}).items()
        if requirement not in verified and not status.startswith("No")
    ]


def pytest_terminal_summary(terminalreporter, config):
    """List the implemented requirements without a test."""
    if config.getoption("requirements"):
        untested = getattr(config, "untested_requirements", [])
        terminalreporter.section(f"{len(untested)} requirements without a test")
        for requirement in untested:
            terminalreporter.line(requirement)


@pytest.fixture(scope="function")
def temporary_directory(directory=".", prefix=""):
    """Create temporary directory and yield its path."""
    temp_directory = tempfile.mkdtemp(prefix=prefix, dir=directory)
    try:
        yield temp_directory
    finally:
        shutil.rmtree(temp_directory)


@pytest.fixture(scope="function")
def temporary_file(contents, file_directory=".", file_prefix=""):
    """Write contents to temporary file and yield it."""
    f = tempfile.NamedTemporaryFile(
        suffix=".py", prefix=file_prefix, delete=False, dir=file_directory
    )
    try:
        f.write(contents.encode())
        f.close()
        yield f.name
    finally:
        os.remove(f.name)


@pytest.fixture(scope="function")
def temporary_pyproject_toml(config, tmp_path):
    """Write a per-test pyproject.toml and return its path."""
    path = tmp_path / "pyproject.toml"
    path.write_text(config, encoding="utf-8")
    return str(path)


@pytest.fixture(scope="function")
def temporary_setup_cfg(config, tmp_path):
    """Write a per-test setup.cfg and return its path."""
    path = tmp_path / "setup.cfg"
    path.write_text(config, encoding="utf-8")
    return str(path)


@pytest.fixture(scope="function")
def run_docformatter(arguments, temporary_file):
    """Run subprocess with same Python path as parent.

    Return subprocess object.
    """
    command = [sys.executable, "-m"]
    if int(os.environ.get("DOCFORMATTER_COVERAGE", "0")):
        command.extend(
            [
                "coverage",
                "run",
                "--branch",
                "--parallel",
                "--omit=*/site-packages/*",
                "-m",
            ]
        )
    command.append("docformatter")

    if "-" not in arguments:
        arguments.append(temporary_file)
    environ = os.environ.copy()
    environ["PYTHONPATH"] = os.pathsep.join(sys.path)
    return subprocess.Popen(
        command + arguments,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.PIPE,
        env=environ,
    )


@pytest.fixture(scope="function")
def test_args(args):
    """Create a set of arguments to use with tests.

    To pass no arguments, just an empty file name:
        @pytest.mark.parametrize("args", [[""]])

    To pass an argument AND empty file name:
        @pytest.mark.parametrize("args", [["--wrap-summaries", "79", ""]])
    """
    parser = argparse.ArgumentParser(
        description="parser object for docformatter tests",
        prog="docformatter",
    )

    changes = parser.add_mutually_exclusive_group()
    changes.add_argument(
        "-i",
        "--in-place",
        action="store_true",
    )
    changes.add_argument(
        "-c",
        "--check",
        action="store_true",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        default=False,
    )
    parser.add_argument(
        "-e",
        "--exclude",
        nargs="*",
    )
    parser.add_argument(
        "-n",
        "--non-cap",
        nargs="*",
    )
    parser.add_argument(
        "-s",
        "--style",
        default="sphinx",
    )
    parser.add_argument(
        "--rest-section-adorns",
        default=DEFAULT_REST_SECTION_ADORNS,
    )
    parser.add_argument(
        "--wrap-summaries",
        default=79,
        type=int,
        metavar="length",
    )
    parser.add_argument(
        "--wrap-descriptions",
        default=72,
        type=int,
        metavar="length",
    )
    parser.add_argument(
        "--force-wrap",
        action="store_true",
        default=False,
    )
    parser.add_argument(
        "--break-on-hyphens",
        action=argparse.BooleanOptionalAction,
        default=True,
    )
    parser.add_argument(
        "--break-long-words",
        action=argparse.BooleanOptionalAction,
        default=True,
    )
    parser.add_argument(
        "--tab-width",
        type=int,
        dest="tab_width",
        metavar="width",
        default=1,
    )
    parser.add_argument(
        "--blank",
        dest="post_description_blank",
        action="store_true",
        default=False,
    )
    parser.add_argument(
        "--pre-summary-newline",
        action="store_true",
        default=False,
    )
    parser.add_argument(
        "--pre-summary-space",
        action="store_true",
        default=False,
    )
    parser.add_argument(
        "--black",
        action="store_true",
        default=False,
    )
    parser.add_argument(
        "--make-summary-multi-line",
        action="store_true",
        default=False,
    )
    parser.add_argument(
        "--close-quotes-on-newline",
        action="store_true",
        default=False,
    )
    parser.add_argument(
        "--range",
        metavar="line",
        dest="line_range",
        default=None,
        type=int,
        nargs=2,
    )
    parser.add_argument(
        "--docstring-length",
        metavar="length",
        dest="length_range",
        default=None,
        type=int,
        nargs=2,
    )
    parser.add_argument(
        "--non-strict",
        action="store_true",
        default=False,
    )
    parser.add_argument(
        "--config",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="test version",
    )
    parser.add_argument(
        "files",
        nargs="+",
    )

    yield parser.parse_args(args)
