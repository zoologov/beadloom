"""Evaluate a GitHub Actions expression the way a runner reads a step's ``if:`` and ``env:``.

**One responsibility:** turn an expression string and the contexts a step sees into the
value the runner would compute, so a test can judge a workflow's conditions by evaluating
them rather than by matching their text.

The subset is the one this repository's shipped action writes: ``!``, ``&&``, ``||``,
``==``, ``!=``, parentheses, single-quoted strings, dotted context paths (``inputs.x``,
``steps.<id>.outputs.<name>``, ``github.event_name``) and the zero-argument status functions
``success()``, ``failure()``, ``always()`` and ``cancelled()``. Anything else raises
:class:`UnsupportedExpressionError` rather than evaluating to a guess.

Two of the runner's rules are modelled because the conditions depend on them:

- An ``if:`` that calls no status function is read as ``success() && (<expression>)``.
- ``==`` and ``!=`` compare strings without regard to case, and an absent context value is
  the empty string, which is falsy.

Read from GitHub's documentation (``Evaluate expressions in workflows and actions`` and
``Contexts reference``), not measured on a runner here. The shipped action's pull request is
where the live run is measured.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

#: Every token the subset knows, in the order the alternatives must be tried.
_TOKEN = re.compile(
    r"\s*(?:(?P<op>&&|\|\||==|!=|!|\(|\))"
    r"|(?P<string>'(?:[^']|'')*')"
    r"|(?P<call>[A-Za-z_][A-Za-z0-9_]*\(\))"
    r"|(?P<path>[A-Za-z_][A-Za-z0-9_\-]*(?:\.[A-Za-z_][A-Za-z0-9_\-]*)*))"
)

#: The status functions. An ``if:`` naming none of them is prefixed with ``success()``.
STATUS_FUNCTIONS = ("success()", "failure()", "always()", "cancelled()")

_WRAPPED = re.compile(r"^\s*\$\{\{(?P<body>.*)\}\}\s*$", re.DOTALL)

Value = str | bool


class UnsupportedExpressionError(ValueError):
    """The expression uses syntax outside the subset this evaluator models."""


@dataclass(frozen=True)
class StepContexts:
    """What one step's expressions can read when the runner reaches that step."""

    values: dict[str, str] = field(default_factory=dict)
    cancelled: bool = False
    failed_before: bool = False

    def call(self, name: str) -> bool:
        if name == "success()":
            return not self.cancelled and not self.failed_before
        if name == "failure()":
            return self.failed_before
        if name == "always()":
            return True
        if name == "cancelled()":
            return self.cancelled
        raise UnsupportedExpressionError(f"unknown function {name}")


def _tokens(text: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    pos = 0
    while pos < len(text.rstrip()):
        match = _TOKEN.match(text, pos)
        if match is None or match.end() == pos:
            raise UnsupportedExpressionError(f"cannot read {text[pos:]!r}")
        kind = match.lastgroup or ""
        out.append((kind, match.group(kind)))
        pos = match.end()
    return out


def _truthy(value: Value) -> bool:
    return value if isinstance(value, bool) else value != ""


def _equal(left: Value, right: Value) -> bool:
    if isinstance(left, str) and isinstance(right, str):
        return left.casefold() == right.casefold()
    return left == right


class _Parser:
    """Recursive descent over ``or := and ('||' and)*``, ``and := not ('&&' not)*``."""

    def __init__(self, tokens: list[tuple[str, str]], contexts: StepContexts) -> None:
        self._tokens = tokens
        self._at = 0
        self._contexts = contexts

    def parse(self) -> Value:
        value = self._or()
        if self._at != len(self._tokens):
            raise UnsupportedExpressionError(f"unread tokens {self._tokens[self._at :]}")
        return value

    def _peek(self) -> str | None:
        return self._tokens[self._at][1] if self._at < len(self._tokens) else None

    def _take(self) -> tuple[str, str]:
        token = self._tokens[self._at]
        self._at += 1
        return token

    def _or(self) -> Value:
        value = self._and()
        while self._peek() == "||":
            self._take()
            right = self._and()
            value = value if _truthy(value) else right
        return value

    def _and(self) -> Value:
        value = self._not()
        while self._peek() == "&&":
            self._take()
            right = self._not()
            value = right if _truthy(value) else value
        return value

    def _not(self) -> Value:
        if self._peek() == "!":
            self._take()
            return not _truthy(self._not())
        return self._comparison()

    def _comparison(self) -> Value:
        left = self._atom()
        if self._peek() in ("==", "!="):
            operator = self._take()[1]
            right = self._atom()
            same = _equal(left, right)
            return same if operator == "==" else not same
        return left

    def _atom(self) -> Value:
        kind, text = self._take()
        if text == "(":
            value = self._or()
            if self._take()[1] != ")":
                raise UnsupportedExpressionError("unbalanced parenthesis")
            return value
        if kind == "string":
            return text[1:-1].replace("''", "'")
        if kind == "call":
            return self._contexts.call(text)
        if kind == "path":
            return self._contexts.values.get(text, "")
        raise UnsupportedExpressionError(f"unexpected {text!r}")


def unwrap(expression: str) -> str:
    """The expression without its ``${{ }}``, if it carries one."""
    match = _WRAPPED.match(expression)
    return match.group("body") if match else expression


def evaluate(expression: str, contexts: StepContexts) -> Value:
    """The value of ``expression`` (with or without ``${{ }}``) under ``contexts``."""
    return _Parser(_tokens(unwrap(expression)), contexts).parse()


def condition_holds(condition: str | None, contexts: StepContexts) -> bool:
    """Whether a step whose ``if:`` is ``condition`` runs, with the implicit ``success()``."""
    body = unwrap(condition) if condition is not None else ""
    if not any(function in body for function in STATUS_FUNCTIONS):
        body = f"success() && ({body})" if body.strip() else "success()"
    return _truthy(evaluate(body, contexts))
