"""Each dependency manifest's comments, removed in its own syntax before a name is read.

A reader of :mod:`beadloom.onboarding.scanner.project_facts` that saw a comment as text read
a quoted word inside it as a dependency: ``"click",  # replaces 'nose'`` declared ``nose``,
and the two apostrophes of ``# VitePress's own parser and markdown-it's port`` declared ``s``
(BDL-UX #475, ``beadloom-xx30``). Every function here returns its text with the comments of
one syntax removed and every string kept whole, so a comment marker inside a string stays
and a quote inside a comment opens nothing. Ruby also drops literal heredoc bodies.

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
from io import StringIO
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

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

#: Quoted labels run to the same quote, including the empty label. Only an
#: unquoted label is an identifier (#536).
_RUBY_HEREDOC = re.compile(
    r"""(?<![\w)\]}'"`])<<(?P<indent>[-~]?)"""
    r"""(?:(?P<quote>["'`])(?P<label>[^\n]*?)(?P=quote)|(?P<bare>[^\W\d]\w*))"""
)
_RUBY_BLOCK_START = re.compile(r"^=begin\b")
_RUBY_BLOCK_END = re.compile(r"^=end\b")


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


def _ruby_openers(line: str) -> Iterator[re.Match[str]]:
    """Scan a declaration line, entering code again inside Ruby ``#{...}`` expressions."""
    # Each frame ends with a quote or a closing brace. A nested hash in an
    # interpolation must not return us to the enclosing string too early.
    ends: list[str] = []
    pos = 0
    while pos < len(line):
        char = line[pos]
        end = ends[-1] if ends else None
        if char == end:
            ends.pop()
        elif end is not None and end != "}":
            if char == "\\":
                pos += 1
            elif end != "'" and line.startswith("#{", pos):
                ends.append("}")
                pos += 1
        elif char == "#":
            break
        elif char in ('"', "'", "`"):
            ends.append(char)
        elif char == "{" and end == "}":
            ends.append("}")
        elif char == "<" and (token := _RUBY_HEREDOC.match(line, pos)):
            yield token
            pos = token.end()
            continue
        pos += 1


def _after_heredoc(lines: list[str], start: int, token: re.Match[str]) -> int:
    """Skip a complete body only. Ruby also uses ``<<`` to append to an array."""
    label = token["bare"] or token["label"]
    for index in range(start, len(lines)):
        line = lines[index]
        candidate = line.lstrip(" \t") if token["indent"] else line
        if candidate.removesuffix("\n") == label:
            return index + 1
    return start


def ruby_declaration_text(text: str) -> str:
    """Keep Gemfile declaration lines, skipping block comments and literal heredoc bodies.

    A declaration may be on the opening line. Several heredocs on that line consume
    successive bodies in order. Only ``<<-`` and ``<<~`` allow indentation on the terminator.
    """
    # Only LF ends a physical line. splitlines() would turn a form feed or a
    # Unicode separator inside literal text into a new candidate terminator.
    lines = list(StringIO(text))
    kept: list[str] = []
    start = 0
    in_comment = False
    for index, line in enumerate(lines):
        if index < start:
            continue
        if in_comment or _RUBY_BLOCK_START.match(line):
            in_comment = _RUBY_BLOCK_END.match(line) is None
            if not in_comment:
                kept.append(line.removeprefix(line.rstrip("\r\n")))
            continue
        kept.append(line)
        start = index + 1
        for token in _ruby_openers(line):
            start = _after_heredoc(lines, start, token)
    return "".join(kept)
