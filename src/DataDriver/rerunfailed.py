"""Pre-run modifier that excludes tests that run PASS last time."""

import re
from pathlib import Path

from robot.api import ExecutionResult, ResultVisitor, SuiteVisitor  # type: ignore
from robot.running.resourcemodel import Variable  # type: ignore
from robot.utils import escape  # type: ignore


class rerunfailed(SuiteVisitor):
    def __init__(self, original_output_xml):
        if not Path(original_output_xml).is_file():
            raise FileNotFoundError(f"{original_output_xml} is no file")
        result = ExecutionResult(original_output_xml)
        results_visitor = DataDriverResultsVisitor()
        result.visit(results_visitor)
        self._failed_tests = results_visitor.failed_tests

    def start_suite(self, suite):
        """Remove tests that match the given pattern."""
        if self.has_no_tests(suite.name):
            suite.tests.clear()
            return
        if self._suite_is_data_driven(suite):
            # A list variable keeps every name as own item (a scalar with several values
            # would be joined to one string). Names are escaped, because the values of
            # a variable are resolved like in a *** Variables *** section.
            # Not ${DYNAMICTESTS}: that variable disables the pabot --testlevelsplit
            # distribution, because DataDriver uses it to select the tests of a pabot worker.
            dynamic_tests = Variable(
                name="@{DATADRIVER_RERUN_TESTS}",
                value=tuple(escape(name) for name in self._failed_tests),
            )
            suite.resource.variables.append(dynamic_tests)
        else:
            suite.tests = [
                t for t in suite.tests if f"{t.parent.name}.{t.name}" in self._failed_tests
            ]

    def has_no_tests(self, name):
        r = re.compile(f"^{re.escape(f'{name}.')}.*$")
        return not bool(list(filter(r.match, self._failed_tests)))

    def _suite_is_data_driven(self, suite):
        for resource in suite.resource.imports:
            if resource.name == "DataDriver":
                return True
        return None

    def end_suite(self, suite):
        """Remove suites that are empty after removing tests."""
        suite.suites = [s for s in suite.suites if s.test_count > 0]

    def visit_test(self, test):
        """Avoid visiting tests and their keywords to save a little time."""


class DataDriverResultsVisitor(ResultVisitor):
    def __init__(self):
        self.failed_tests = []

    def start_test(self, test):
        if test.status == "FAIL":
            self.failed_tests.append(f"{test.parent.name}.{test.name}")
