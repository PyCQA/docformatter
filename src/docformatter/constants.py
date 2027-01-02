#!/usr/bin/env python
#
#       docformatter.constants.py is part of the docformatter project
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
"""This module provides docformatter's constants."""

# TODO: Move these constants to the configuration file and/or command line.
ABBREVIATIONS = (
    "e.g.",
    "i.e.",
    "et. al.",
    "etc.",
    "Dr.",
    "Mr.",
    "Mrs.",
    "Ms.",
)

ALEMBIC_REGEX = r"^(Revision ID|Revises|Create Date): {0,}"
"""Regular expression to use for finding alembic headers."""

BULLET_REGEX = r"\s*[*\-+\u2022\u2023\u2043] [\S ]+"
"""Regular expression to use for finding bullet lists."""

CODE_PATTERN_REGEX = (
    r"^ {0,}(assert|async|await|break|class|continue|def|del|do|elif|else|except|"
    r"finally|for|global|if|import|lambda|pass|print|raise|return|super|try|while|"
    r"with|yield)"
)
"""Regular expression to use for finding code patterns."""

ENUM_REGEX = r"\s*(\d\.|(#\.|\(?[\d#]\)) )"
"""Regular expression to use for finding enumerated lists."""

EPYTEXT_REGEX = r"@[a-zA-Z0-9_\-\s]+:"
"""Regular expression to use for finding Epytext-style field lists."""

GOOGLE_REGEX = r"^ *[a-zA-Z0-9_\- ]*:$"
"""Regular expression to use for finding Google-style field lists."""

GOOGLE_SECTION_NAMES = (
    "Args",
    "Arguments",
    "Attention",
    "Attributes",
    "Caution",
    "Danger",
    "Error",
    "Example",
    "Examples",
    "Hint",
    "Important",
    "Keyword Args",
    "Keyword Arguments",
    "Methods",
    "Note",
    "Notes",
    "Other Parameters",
    "Parameters",
    "Raises",
    "Raise",
    "Receives",
    "Receive",
    "References",
    "Returns",
    "Return",
    "See Also",
    "Tip",
    "Todo",
    "Warn",
    "Warns",
    "Warning",
    "Warnings",
    "Yields",
    "Yield",
)
"""Section headers recognized as Google-style sections."""

GOOGLE_SECTION_REGEX = r"^[ \t]*(" + "|".join(GOOGLE_SECTION_NAMES) + r")[ \t]*:[ \t]*$"
"""Regular expression to use for finding Google-style section headers."""

GOOGLE_WRAPPABLE_SECTIONS = frozenset(
    {
        "args",
        "arguments",
        "return",
        "returns",
    }
)
"""Google section names whose entries should be wrapped independently."""

CODE_FENCE_REGEX = r"^[ \t]*```[^`\n]*$"
"""Regular expression to use for finding the lines around a Markdown code block."""

GRID_TABLE_REGEX = r"^[ \t]*\+-[-+ ]*-\+[ \t]*$"
"""Regular expression to use for finding the borders of reST grid tables."""

GOOGLE_ENTRY_REGEX = (
    r"^([ \t]*)(\*{0,2}[A-Za-z_][\w]*)[ \t]*(?:\(([^)]*)\))?[ \t]*:"
    r"(?![\w+.:-]+:`)[ \t]*(.*)$"
)
"""Regular expression to use for finding Google-style section entries.

Notes
-----
The colon must not start a role, as in ``to :meth:`connect```.  Matches lines such
as::

    host: Hostname used by the database connection.
    stream (BinaryIO): Binary stream (usually a file object).
    *args: Variable length argument list.
    **kwargs: Arbitrary keyword arguments.
"""

LINE_BLOCK_REGEX = r"(\A|\n[ \t]*\n)[ \t]*\|( |\n|\Z)"
"""Regular expression to use for finding reST line blocks."""

LITERAL_REGEX = r"[\S ]*::"
"""Regular expression to use for finding literal blocks."""

NUMPY_REGEX = r"^\s[a-zA-Z0-9_\- ]+ ?: [\S ]+"
"""Regular expression to use for finding Numpy-style field lists."""

NUMPY_SECTION_REGEX = (
    r"^ *?(Parameters|Other Parameters|Returns|Raises|See "
    r"Also|Notes|Examples|References|Yields|Warns|Warnings|Receives|"
    r"Attributes|Methods)\n[- ]+"
)
"""Regular expression to use for finding Numpy section headers."""

OPTION_REGEX = r"^ {0,}-{1,2}[\S ]+ \w+"
"""Regular expression to use for finding option lists."""

REST_DIRECTIVE_REGEX = r"^( {0,}\.\. .+?:{1,2}.*\n(?:[ \t]{1,}.*\n|\n)*)"
"""Regular expression to use for finding reST directives."""

REST_INLINE_REGEX = r"(?<!^\.{2} )(:)*([*]{1,2}|_?[`]{1,2}|[|\[])[\w <>:.-]+([*]{1,2}|[`]{1,2}_?|[|]|[\]]_?)"  # noqa: E501
"""Regular expression to use for finding inline reST markup."""

REST_SECTION_REGEX = (
    r"(^ *[#\*=\-^\'\"\+_\~`\.\:]+\n)?[\w ]+\n *[#\*=\-^\'\"\+_\~`\.\:]+(?= *(?:\n|\Z))"
)
"""Regular expression to use for finding reST section headers."""

SIMPLE_TABLE_REGEX = r"^[ \t]*=+(?: +=+)+[ \t]*$"
"""Regular expression to use for finding the borders of reST simple tables."""

DEFAULT_REST_SECTION_ADORNS = r"[!\"#$%&'()*+,-./:;<=>?@[\]^_`{|}~]{4,}"
"""Default regular expression for the --rest-section-adorns option."""

# Field names are extensible. Match the reST marker separately so custom fields
# do not need to be added to Sphinx's legacy, permissive pattern below.
# https://docutils.sourceforge.io/docs/ref/rst/restructuredtext.html#field-lists
REST_FIELD_REGEX = (
    r":(?![: \t])(?:[^:\\\r\n]|\\.|:(?![ `\t\r\n]|$))*(?<![ \t]):(?=[ \t]|$)"
)
"""Regular expression for extensible reST field markers."""

# Complete list:
# https://www.sphinx-doc.org/en/master/usage/domains/python.html#info-field-lists
SPHINX_FIELD_PATTERNS = (
    "arg|"
    "cvar|"
    "except|"
    "ivar|"
    "key|"
    "meta|"
    "param|"
    "raise|"
    "return|"
    "rtype|"
    "type|"
    "var|"
    "yield"
)

SPHINX_REGEX = rf":({SPHINX_FIELD_PATTERNS})[a-zA-Z0-9_\-.() ]*:"
"""Regular expression to use for finding Sphinx-style field lists."""

URL_PATTERNS = (
    "afp|"
    "apt|"
    "bitcoin|"
    "chrome|"
    "cvs|"
    "dav|"
    "dns|"
    "file|"
    "finger|"
    "fish|"
    "ftp|"
    "ftps|"
    "git|"
    "http|"
    "https|"
    "imap|"
    "ipp|"
    "ipps|"
    "irc|"
    "irc6|"
    "ircs|"
    "jar|"
    "ldap|"
    "ldaps|"
    "mailto|"
    "news|"
    "nfs|"
    "nntp|"
    "pop|"
    "rsync|"
    "s3|"
    "sftp|"
    "shttp|"
    "sip|"
    "sips|"
    "smb|"
    "sms|"
    "snmp|"
    "ssh|"
    "svn|"
    "telnet|"
    "vnc|"
    "xmpp|"
    "xri"
)
"""The URL patterns to look for when finding links.

Based on the table at
<https://en.wikipedia.org/wiki/List_of_URI_schemes>
"""

# This is the regex used to find URL links:
#
# (__ |`{{2}}|`\w[\w. :#\n]*(?=<)|\.\. _[\w. :]+|')? finds links that
# should remain on a single line even if it exceeds the wrap length.
#   __ is used to find to underscores followed by a single space.
#   This finds patterns like: __ https://sw.kovidgoyal.net/kitty/graphics-protocol/
#
#   `{{2}} is used to find two back-tick characters.
#   This finds patterns like: ``http://www.example.com``
#
#   `\w[\w. :#\n]*(?=<) matches the back-tick immediately followed by one
#   letter, then followed by any number of letters, numbers, periods, spaces, colons,
#   hash marks or newlines, followed by an opening angle bracket.
#   This finds patterns like: `Link text <https://domain.invalid/>`_
#
#   \.\. _[\w. :]+ matches the pattern .. followed by a space and an
#   underscore, then letters, periods, spaces, or colons.
#   This finds patterns like: .. _a link: https://domain.invalid/
#
#   ' matches a single quote.
#   This finds patterns like: 'http://www.example.com'
#
#   ? matches the previous pattern between zero or one times.
#
# <?(?<![A-Za-z0-9_./+-])({URL_PATTERNS}):(?!`)(//)?(\S*)>? is used to find
# the actual link.
#   <? matches the character < between zero and one times.
#   (?<![A-Za-z0-9_./+-]) makes sure the scheme is not the end of a longer word.
#   This ignores words like: profile:read or path/to/file:12
#   Only ASCII letters count, since a link can follow other scripts without a
#   space, as in Chinese or Japanese text.
#
#   ({URL_PATTERNS}) matches one of the strings in the variable
#   URL_PATTERNS
#   : matches a colon.
#   (?!`) makes sure the colon does not end the name of a reST role.
#   This ignores roles like: :file:`/etc/hosts`
#
#   (//)? matches two forward slashes zero or one time.
#   (\S*) matches any non-whitespace character between zero and infinity times.
#   >? matches the character > between zero and one times.
URL_REGEX = (
    rf"(__ |`{{2}}|`\w[\w. :#\n]*(?=<)|\.\. _[\w. :]+|')?<?"
    rf"(?<![A-Za-z0-9_./+-])({URL_PATTERNS}):(?!`)(\//)?(\S*)>?"
)

URL_SKIP_REGEX = rf"({URL_PATTERNS}):(/){{0,2}}(``|'|[)\]}}>.,;:!?\"]*$)"
"""The regex used to ignore found hyperlinks.

URLs that don't actually contain a domain, but only the URL pattern should be treated
like simple text. This will ignore URLs like ``http://`` or
'ftp:`.

({URL_PATTERNS}) matches one of the URL patterns.
:(/){{0,2}} matches a colon followed by up to two forward slashes.
(``|'|[...]*$) matches a double back-tick, a single quote, or nothing but closing
punctuation (a bracket, quote, comma, period, etc.) up to the end of the found link.
"""

# Keep these constants as constants.
MAX_PYTHON_VERSION = (3, 11)

DEFAULT_INDENT = 4
"""The default indentation for docformatter."""

HEURISTIC_MIN_LIST_ASPECT_RATIO = 0.4
"""The minimum aspect ratio to consider a list."""

STR_QUOTE_TYPES = (
    '"""',
    "'''",
)
RAW_QUOTE_TYPES = (
    'r"""',
    'R"""',
    "r'''",
    "R'''",
)
UCODE_QUOTE_TYPES = (
    'u"""',
    'U"""',
    "u'''",
    "U'''",
)
QUOTE_TYPES = STR_QUOTE_TYPES + RAW_QUOTE_TYPES + UCODE_QUOTE_TYPES
