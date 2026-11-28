# Copyright 2018-  René Rohner
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


import csv
import os
import tempfile
from pathlib import Path

from DataDriver.utils import debug

from .AbstractReaderClass import AbstractReaderClass, ReaderConfig


class pict_reader(AbstractReaderClass):
    def __init__(self, reader_config: ReaderConfig):
        super().__init__(reader_config)
        file = self.file or ""
        # unique file per reader: parallel pabot processes must not share it
        handle, self.pictout_file = tempfile.mkstemp(
            prefix=f"{Path(file).stem}_", suffix=".pictout"
        )
        os.close(handle)

    def get_data_from_source(self):
        try:
            self._register_dialect()
            self._create_generated_file_from_model_file()
            self._read_generated_file_to_dictionaries()
        finally:
            Path(self.pictout_file).unlink(missing_ok=True)
        return self.data_table

    @staticmethod
    def _register_dialect():
        csv.register_dialect(
            "PICT",
            delimiter="\t",
            skipinitialspace=False,
            lineterminator="\r\n",
            quoting=csv.QUOTE_NONE,
        )

    def _create_generated_file_from_model_file(self):
        args = self.pict_options if hasattr(self, "pict_options") else ""
        debug(f'pict "{self.file}" {args} > "{self.pictout_file}"')
        os.system(f'pict "{self.file}" {args} > "{self.pictout_file}"')

    def _read_generated_file_to_dictionaries(self):
        try:
            with Path(self.pictout_file).open(encoding="utf_8") as csvfile:
                reader = csv.reader(csvfile, "PICT")
                for row_index, row in enumerate(reader):
                    if row_index == 0:
                        row_of_variables = []
                        for cell in row:
                            row_of_variables.append(f"${{{cell}}}")
                        self._analyse_header(row_of_variables)
                    else:
                        self._read_data_from_table(row)
        finally:
            Path(self.pictout_file).unlink(missing_ok=True)
