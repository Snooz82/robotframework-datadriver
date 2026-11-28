"""Deprecated: use ``robot.variables.search_variable`` instead.

DataDriver up to 1.11 shipped its own copy of Robot Framework's variable search in this
module. DataDriver itself uses Robot Framework's implementation now. This module is kept so
that custom readers importing it keep working. Its ``VariableMatch`` keeps the old behaviour:
``is_variable``, ``is_list_variable`` and ``is_dict_variable`` are properties (Robot Framework's
``VariableMatch`` has methods), and ``@{list}[0]`` is no list variable.
"""

import warnings

from robot.errors import VariableError  # type: ignore  # noqa: F401  # was importable here
from robot.variables.search import search_variable as _rf_search_variable  # type: ignore
from robot.variables.search import unescape_variable_syntax  # type: ignore

warnings.warn(
    "DataDriver.search is deprecated, use robot.variables.search_variable instead.",
    DeprecationWarning,
    stacklevel=2,
)


def search_variable(string, identifiers="$@&%*", ignore_errors=False):
    if not (isinstance(string, str) and "{" in string):
        return VariableMatch(string)
    match = _rf_search_variable(string, identifiers, ignore_errors=ignore_errors)
    return VariableMatch(
        match.string, match.identifier, match.base, match.items, match.start, match.end
    )


class VariableMatch:
    def __init__(self, string, identifier=None, base=None, items=(), start=-1, end=-1):
        self.string = string
        self.identifier = identifier
        self.base = base
        self.items = items
        self.start = start
        self.end = end

    def resolve_base(self, variables, ignore_errors=False):
        if self.identifier:
            internal = _rf_search_variable(self.base, ignore_errors=ignore_errors)
            self.base = variables.replace_string(
                internal,
                custom_unescaper=unescape_variable_syntax,
                ignore_errors=ignore_errors,
            )

    @property
    def name(self):
        return f"{self.identifier}{{{self.base}}}" if self else None

    @property
    def before(self):
        return self.string[: self.start] if self.identifier else self.string

    @property
    def match(self):
        return self.string[self.start : self.end] if self.identifier else None

    @property
    def after(self):
        return self.string[self.end :] if self.identifier else None

    @property
    def is_variable(self):
        return bool(
            self.identifier and self.base and self.start == 0 and self.end == len(self.string)
        )

    @property
    def is_list_variable(self):
        return bool(self.is_variable and self.identifier == "@" and not self.items)

    @property
    def is_dict_variable(self):
        return bool(self.is_variable and self.identifier == "&" and not self.items)

    def __bool__(self):
        return self.identifier is not None

    def __str__(self):
        if not self:
            return "<no match>"
        items = "".join(f"[{i}]" for i in self.items) if self.items else ""
        return f"{self.identifier}{{{self.base}}}{items}"


class VariableSearcher:
    def __init__(self, identifiers, ignore_errors=False):
        self.identifiers = identifiers
        self.ignore_errors = ignore_errors

    def search(self, string):
        return search_variable(string, self.identifiers, self.ignore_errors)


class VariableIterator:
    def __init__(self, string, identifiers="$@&%*"):
        self._string = string
        self._identifiers = identifiers

    def __iter__(self):
        remaining = self._string
        while True:
            match = search_variable(remaining, self._identifiers)
            if not match:
                break
            remaining = match.after
            yield match.before, match.match, remaining

    def __len__(self):
        return sum(1 for _ in self)

    def __bool__(self):
        try:
            next(iter(self))
        except StopIteration:
            return False
        else:
            return True
