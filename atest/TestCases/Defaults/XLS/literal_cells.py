"""Exercise the XLS reader's pandas options without an extra XLS writer dependency."""

from io import BytesIO

from openpyxl import Workbook

from DataDriver.ReaderConfig import ReaderConfig
from DataDriver.xls_reader import xls_reader


def read_literal_cells(preserve_types):
    workbook = Workbook()
    workbook.active.append(["*** Test Cases ***", "${code}", "${blank}", "${quantity}"])
    workbook.active.append(["NA", "null", None, 0])
    with BytesIO() as stream:
        workbook.save(stream)
        config = ReaderConfig(file=stream, sheet_name=0, preserve_xls_types=preserve_types)
        return xls_reader(config).get_data_from_source()[0]
