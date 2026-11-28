"""Builds the DYNAMICTESTS value like the pabot dispatcher and reads it like a pabot worker."""

from types import SimpleNamespace

from robot.libraries.BuiltIn import BuiltIn
from robot.utils import escape

from DataDriver import DataDriver
from DataDriver.utils import get_filter_dynamic_test_names


def hand_over_test_names(*test_names: str) -> list:
    dispatcher = DataDriver.__new__(DataDriver)
    dispatcher.suite_name = "Suite"
    variable = dispatcher._dynamic_tests_variable([SimpleNamespace(name=n) for n in test_names])
    name, value = variable.split(":", 1)
    # escape(): set_test_variable resolves escapes, the worker gets the value as it is
    BuiltIn().set_test_variable(f"${{{name}}}", escape(value))
    return [n for n in get_filter_dynamic_test_names() if n]


def atomic_worker_variables(test_name: str) -> list:
    """The variables the dispatcher hands over for one test with optimize_pabot=Atomic."""
    dispatcher = DataDriver.__new__(DataDriver)
    dispatcher.suite_name = "Suite"
    calls = []
    pabotlib = SimpleNamespace(run_keyword=lambda name, args, kwargs: calls.append(args[1]))
    dispatcher._add_test_to_pabot_queue(pabotlib, [SimpleNamespace(name=test_name)])
    return calls[0]
