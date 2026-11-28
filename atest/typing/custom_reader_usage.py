"""Type check of DataDriver's public API from a user's point of view.

Run with ``invoke typecheck``: mypy checks this file against the *installed*
DataDriver package, so it fails if the package is not marked as typed (py.typed)
or if the annotations do not match the documented usage.
https://github.com/Snooz82/robotframework-datadriver/issues/102
"""

from DataDriver import DataDriver
from DataDriver.AbstractReaderClass import AbstractReaderClass
from DataDriver.ReaderConfig import TestCaseData


class MyReader(AbstractReaderClass):
    def get_data_from_source(self) -> list[TestCaseData]:
        return [TestCaseData("test 1", {"${var}": "1"}, ["tag"])]


by_class = DataDriver(reader_class=MyReader)
by_name = DataDriver(reader_class="my_reader")
by_path = DataDriver(reader_class="path/to/my_reader.py")
