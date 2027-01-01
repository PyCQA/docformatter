# pylint: skip-file
# type: ignore
#
#       tests.test_utility_functions.py is part of the docformatter project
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
"""Module for testing utility functions used when processing docstrings."""


# Standard Library Imports
import contextlib
import sys

with contextlib.suppress(ImportError):
    if sys.version_info >= (3, 11):
        # Standard Library Imports
        import tomllib
    else:
        # Third Party Imports
        import tomli as tomllib

# Third Party Imports
import pytest

# docformatter Package Imports
from docformatter.util import find_py_files, has_correct_length, is_in_range

with open("tests/_data/string_files/utility_functions.toml", "rb") as f:
    TEST_STRINGS = tomllib.load(f)


@pytest.mark.unit
@pytest.mark.parametrize(
    "test_key",
    [
        "has_correct_length_none",
        "has_correct_length_start_in_range",
        "has_correct_length_end_in_range",
        "has_correct_length_both_in_range",
        "has_correct_length_start_out_of_range",
        "has_correct_length_end_out_of_range",
        "has_correct_length_both_out_of_range",
    ],
)
def test_has_correct_length(test_key):
    """Test has_correct_length() function."""
    length_range = TEST_STRINGS[test_key]["length_range"]
    start = TEST_STRINGS[test_key]["start"]
    end = TEST_STRINGS[test_key]["end"]
    expected = TEST_STRINGS[test_key]["expected"]

    if length_range == "None":
        length_range = None

    result = has_correct_length(length_range, start, end)
    assert result == expected, f"\nFailed {test_key}\nExpected {expected}\nGot {result}"


@pytest.mark.unit
@pytest.mark.parametrize(
    "test_key",
    [
        "is_in_range_none",
        "is_in_range_start_in_range",
        "is_in_range_end_in_range",
        "is_in_range_both_in_range",
        "is_in_range_out_of_range",
    ],
)
def test_is_in_range(test_key):
    """Test is_in_range() function."""
    line_range = TEST_STRINGS[test_key]["line_range"]
    start = TEST_STRINGS[test_key]["start"]
    end = TEST_STRINGS[test_key]["end"]
    expected = TEST_STRINGS[test_key]["expected"]

    if line_range == "None":
        line_range = None

    result = is_in_range(line_range, start, end)
    assert result == expected, f"\nFailed {test_key}\nExpected {expected}\nGot {result}"


@pytest.mark.unit
@pytest.mark.parametrize(
    "test_key, recursive",
    [
        ("find_py_file", False),
        ("find_py_file_recursive", True),
        ("skip_hidden_py_file", False),
        ("skip_hidden_py_file_recursive", True),
        ("ignore_non_py_file", False),
        ("ignore_non_py_file_recursive", True),
        ("exclude_py_file", False),
        ("exclude_py_file_recursive", True),
        ("exclude_multiple_files", False),
        ("exclude_multiple_files_recursive", True),
    ],
)
def test_find_py_files(test_key, recursive):
    """Test find_py_files() function."""
    sources = TEST_STRINGS[test_key]["sources"]
    exclude = TEST_STRINGS[test_key]["exclude"]
    expected = TEST_STRINGS[test_key]["expected"]

    result = list(find_py_files(sources, recursive, exclude))
    assert result == expected, f"\nFailed {test_key}\nExpected {expected}\nGot {result}"


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.5")
def test_find_py_files_skips_excluded_directory_and_continues(tmp_path):
    """Skip an excluded directory without stopping its sibling traversal."""
    root = tmp_path / "project"
    excluded = root / "a_excluded"
    nested_excluded = excluded / "nested"
    included = root / "z_included"
    nested_included_excluded = included / "a_excluded"
    nested_excluded.mkdir(parents=True)
    nested_included_excluded.mkdir(parents=True)
    (excluded / "excluded.py").touch()
    (nested_excluded / "nested.py").touch()
    (included / "included.py").touch()
    (nested_included_excluded / "nested_excluded.py").touch()

    result = list(find_py_files([str(root)], recursive=True, exclude=["a_excluded"]))

    assert result == [str(included / "included.py")]


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.5")
def test_find_py_files_excludes_file_by_path_recursive(tmp_path):
    """Exclude one nested file without excluding its namesake."""
    excluded = tmp_path / "ignored" / "sample.py"
    included = tmp_path / "kept" / "sample.py"
    for path in (excluded, included):
        path.parent.mkdir()
        path.touch()

    result = list(
        find_py_files([str(tmp_path)], recursive=True, exclude=[str(excluded)])
    )

    assert result == [str(included)]


@pytest.mark.unit
@pytest.mark.requirement("docformatter_11.6.1")
def test_find_py_files_skips_hidden_directory_recursive(tmp_path):
    """Skip hidden directories when recursing even if not in exclude."""
    root = tmp_path / "project"
    hidden = root / ".hidden"
    nested_hidden = hidden / "nested"
    visible = root / "visible"
    nested_hidden.mkdir(parents=True)
    visible.mkdir(parents=True)
    (hidden / "hidden.py").touch()
    (nested_hidden / "nested.py").touch()
    (visible / "visible.py").touch()

    result = list(find_py_files([str(root)], recursive=True, exclude=None))

    assert result == [str(visible / "visible.py")]

