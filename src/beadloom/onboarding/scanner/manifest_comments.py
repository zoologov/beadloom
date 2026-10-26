"""Each dependency manifest's comments, removed in its own syntax before a name is read.

A reader of :mod:`beadloom.onboarding.scanner.project_facts` that saw a comment as text read
a quoted word inside it as a dependency: ``"click",  # replaces 'nose'`` declared ``nose``,
and the two apostrophes of ``# VitePress's own parser and markdown-it's port`` declared ``s``
(BDL-UX #475, ``beadloom-xx30``). Every function here returns its text with the comments of
one syntax removed and every string kept whole, so a comment marker inside a string stays
and a quote inside a comment opens nothing.

A string is matched before a comment marker at the same position, and the scan runs left to
right, so whichever opens first wins — the rule each syntax's own lexer applies. What a
syntax holds that is neither a string nor a comment is kept as written.

The TOML syntax is lexed here rather than parsed with ``tomllib``: ``tomllib`` is 3.11+, and
``tomli`` is not a runtime dependency, so a parse would answer on 3.10 differently from 3.13
— the reason :mod:`beadloom.application.rooms` states. TOML's comment rule is one sentence
(a ``#`` outside a string runs to the end of its line), and the four string forms are
matched whole.
"""

# beadloom:domain=onboarding
# beadloom:feature=agent-prime

from __future__ import annotations

import re

#: A TOML string in any of its four forms, as a pattern a TOML lexer composes. A multi-line
#: form is tried before the one-line form of the same quote; a one-line string does not cross
#: its line. The comment remover below and the table-header reader of
#: :mod:`beadloom.onboarding.scanner.project_facts` both start from it, so the two agree on
#: where a string ends (BDL-UX #480).
TOML_STRING_PATTERN = (
    r'"""(?:\\[\s\S]|[^\\])*?"""'
    r"|'''[\s\S]*?'''"
    r'|"(?:\\.|[^"\\\n])*"'
    r"|'[^'\n]*'"
)

#: A TOML string in any of its four forms, or a comment.
_TOML_LEXEME_RE = re.compile(rf"{TOML_STRING_PATTERN}|(?P<comment>#[^\n]*)")

#: A Groovy string (``build.gradle``), or a ``//`` line comment, or a ``/* */`` block.
_C_LIKE_LEXEME_RE = re.compile(
    r'"""[\s\S]*?"""'
    r"|'''[\s\S]*?'''"
    r'|"(?:\\.|[^"\\\n])*"'
    r"|'(?:\\.|[^'\\\n])*'"
    r"|(?P<comment>//[^\n]*|/\*[\s\S]*?\*/)"
)

#: An XML comment (``pom.xml``); XML allows no ``--`` inside one, so the first ``-->`` ends it.
_XML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")

#: A Ruby ``=begin`` / ``=end`` block (``Gemfile``), each marker at the start of its line; an
#: unterminated block runs to the end of the file, as Ruby reads it. A ``#`` comment needs no
#: removal: the Gemfile reader reads a ``gem`` only at the start of a line.
_RUBY_BLOCK_COMMENT_RE = re.compile(r"^=begin\b[\s\S]*?(?:^=end\b[^\n]*|\Z)", re.MULTILINE)


def _without(pattern: re.Pattern[str], text: str, replacement: str) -> str:
    """*text* with every ``comment`` match of *pattern* replaced and every other match kept."""
    return pattern.sub(
        lambda match: replacement if match.group("comment") is not None else match.group(),
        text,
    )


def toml_without_comments(text: str) -> str:
    """*text* with every TOML comment removed; its line break stays."""
    return _without(_TOML_LEXEME_RE, text, "")


def groovy_without_comments(text: str) -> str:
    """*text* with every ``//`` and ``/* */`` comment replaced by one space."""
    return _without(_C_LIKE_LEXEME_RE, text, " ")


def xml_without_comments(text: str) -> str:
    """*text* with every ``<!-- -->`` comment removed."""
    return _XML_COMMENT_RE.sub("", text)


def ruby_without_block_comments(text: str) -> str:
    """*text* with every ``=begin`` / ``=end`` block removed."""
    return _RUBY_BLOCK_COMMENT_RE.sub("", text)
