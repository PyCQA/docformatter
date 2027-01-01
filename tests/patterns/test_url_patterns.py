# pylint: skip-file
# type: ignore
#
#       tests.patterns.test_url_patterns.py is part of the docformatter project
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
"""Module for testing the URL pattern detection functions."""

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
from docformatter.patterns import do_find_links, do_skip_link

with open("tests/_data/string_files/url_patterns.toml", "rb") as f:
    TEST_STRINGS = tomllib.load(f)


@pytest.mark.unit
@pytest.mark.parametrize(
    "test_key",
    [
        "apple_filing_protocol",
        "network_filing_system",
        "samba_filing_system",
        "apt",
        "bitcoin",
        "chrome",
        "java_compressed_archive",
        "concurrent_version_system",
        "git",
        "subversion",
        "domain_name_system",
        "file_transfer_protocol",
        "secure_file_transfer_protocol",
        "ssh_file_transfer_protocol",
        "finger",
        "rsync",
        "telnet",
        "virtual_network_computing",
        "extensible_resource_identifier",
        "fish",
        "ssh",
        "webdav_transfer_protocol",
        "hypertext_transfer_protocol",
        "secure_hypertext_transfer_protocol",
        "obsolete_secure_hypertext_transfer_protocol",
        "imap",
        "smtp",
        "pop",
        "internet_printing_protocol",
        "secure_internet_printing_protocol",
        "internet_relay_chat",
        "internet_relay_chat_v6",
        "secure_internet_relay_chat",
        "short_message_service",
        "extensible_messaging_and_presence_protocol",
        "ldap",
        "secure_ldap",
        "amazon_s3",
        "usenet",
        "nntp",
        "session_initiation_protocol",
        "secure_session_initiation_protocol",
        "simple_network_management_protocol",
    ],
)
def test_do_find_links(test_key):
    source = TEST_STRINGS[test_key]["instring"]
    expected = TEST_STRINGS[test_key]["expected"]

    result = do_find_links(source)
    assert (
        result[0][0] == expected[0]
    ), f"\nFailed {test_key}\nExpected {expected[0]}\nGot {result[0][0]}"
    assert (
        result[0][1] == expected[1]
    ), f"\nFailed {test_key}\nExpected {expected[0]}\nGot {result[0][1]}"


@pytest.mark.unit
@pytest.mark.parametrize(
    "test_key, index",
    [
        ("only_link_patterns", (70, 76)),
        ("only_link_patterns", (137, 145)),
        ("already_wrapped_url", (70, 117)),
    ],
)
def test_do_skip_link(test_key, index):
    source = TEST_STRINGS[test_key]["instring"]
    expected = TEST_STRINGS[test_key]["expected"]

    result = do_skip_link(source, index)
    assert result == expected, f"\nFailed {test_key}\nExpected {expected}\nGot {result}"


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.3.1")
@pytest.mark.parametrize(
    "link",
    [
        ".. _a link: https://domain.invalid/path",
        ".. _a.link: https://domain.invalid/path",
        "__ https://domain.invalid/path",
        "`Link text <https://domain.invalid/path>`_",
        "`Link.text <https://domain.invalid/path>`_",
        "`A <https://domain.invalid/path>`_",
        "``https://domain.invalid/path``",
        "'https://domain.invalid/path'",
    ],
)
def test_do_find_complete_link(link):
    """Include the markup prefix when identifying supported link forms."""
    source = f"    {link}\n"
    assert do_find_links(source) == [(4, 4 + len(link))]


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.3")
@pytest.mark.parametrize("text", ["详情请见", "詳しくは", "voilà"])
def test_do_find_link_right_after_other_script(text):
    """Find a link that follows non-ASCII text without a space."""
    link = "https://domain.invalid/path"
    start = 4 + len(text)
    assert do_find_links(f"    {text}{link}\n") == [(start, start + len(link))]


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.3.3")
@pytest.mark.parametrize(
    "text",
    [
        ".. _a link: no URL here",
        "`Link text without a URL`_",
        "A sentence with periods... and no link.",
        "The settings are read from :file:`/etc/app/config.toml`.",
        "Use the narrower scope profile:read instead.",
        "The error is in path/to/file:12 or in my-file:12.",
    ],
)
def test_do_not_find_links_in_plain_text(text):
    assert do_find_links(text) == []


@pytest.mark.unit
@pytest.mark.requirement("docformatter_10.1.3.3")
@pytest.mark.parametrize(
    "prefix",
    [
        ".. a link: ",
        "`kitty graphics protocol`__.\n\n__ ",
        "`Link text`_ and then ",
    ],
)
def test_do_not_include_unrelated_markup_in_link(prefix):
    url = "https://domain.invalid/path"
    source = prefix + url
    start = len(prefix) - 3 if prefix.endswith("__ ") else len(prefix)
    assert do_find_links(source) == [(start, len(source))]
