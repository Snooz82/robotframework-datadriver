"""Simulates two pict_reader instances of parallel pabot processes.

On Windows time.monotonic() has a resolution of ~15 ms, so two processes that start
at the same time get the same value. Both readers must still get their own data.
"""

from unittest import mock

from DataDriver.pict_reader import pict_reader
from DataDriver.ReaderConfig import ReaderConfig


def read_pict_twice_with_same_timestamp(model_file: str) -> list[int]:
    with mock.patch("time.monotonic", return_value=1234.5):
        readers = [pict_reader(ReaderConfig(file=model_file)) for _ in range(2)]
    for reader in readers:  # like two processes: both generate first ...
        reader._register_dialect()
        reader._create_generated_file_from_model_file()
    counts = []
    for reader in readers:  # ... then both read their generated file
        reader._read_generated_file_to_dictionaries()
        counts.append(len(reader.data_table))
    return counts
