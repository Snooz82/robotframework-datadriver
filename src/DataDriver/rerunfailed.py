"""Pre-run modifier that excludes tests that run PASS last time."""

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
        failed_tests = self._failed_tests_of(suite.full_name)
        if not failed_tests:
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
                value=tuple(escape(name) for name in failed_tests),
            )
            suite.resource.variables.append(dynamic_tests)
        else:
            suite.tests = [t for t in suite.tests if t.full_name in failed_tests]

    def has_no_tests(self, name):
        return not self._failed_tests_of(name)

    def _failed_tests_of(self, suite_name):
        """Failed tests below the suite ``suite_name``, named as in the current run.

        The failed tests are identified by their full name. If the current run has other
        sources than the original run, the name of the top suite differs: with fewer
        sources the current suite name is the end of the original one
        (``Top.First.Dd`` -> ``First.Dd``), with more sources it is the other way round.
        """
        names = []
        for failed in self._failed_tests:
            if failed.startswith(f"{suite_name}."):
                names.append(failed)
                continue
            dot = failed.find(".")
            while dot != -1:
                failed_suite = failed[:dot]
                if failed_suite.endswith(f".{suite_name}") or suite_name.endswith(
                    f".{failed_suite}"
                ):
                    names.append(f"{suite_name}.{failed[dot + 1 :]}")
                    break
                dot = failed.find(".", dot + 1)
        return names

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
            self.failed_tests.append(test.full_name)
