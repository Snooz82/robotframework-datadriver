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


from typing import Any

from robot.utils import DotDict  # type: ignore

from .utils import PabotOpt, TagHandling


class ReaderConfig:
    TEST_CASE_TABLE_NAME = "*** Test Cases ***"

    def __init__(
        self,
        file: str | None = None,
        encoding: str | None = None,
        dialect: str | None = None,
        delimiter: str | None = None,
        quotechar: str | None = None,
        escapechar: str | None = None,
        doublequote: bool | None = None,
        skipinitialspace: bool | None = None,
        lineterminator: str | None = None,
        sheet_name: Any = None,
        reader_class: Any = None,
        file_search_strategy: str = "path",
        file_regex: str | None = None,
        include: str | None = None,
        exclude: str | None = None,
        handle_template_tags: TagHandling = TagHandling.UnsetTags,
        list_separator: str | None = ",",
        config_keyword: str | None = None,
        optimize_pabot: PabotOpt = PabotOpt.Equal,
        **kwargs,
    ):
        self.file = file
        self.encoding = encoding
        self.dialect = dialect
        self.delimiter = delimiter
        self.quotechar = quotechar
        self.escapechar = escapechar
        self.doublequote = doublequote
        self.skipinitialspace = skipinitialspace
        self.lineterminator = lineterminator
        self.sheet_name = sheet_name
        self.reader_class = reader_class
        self.file_search_strategy = file_search_strategy
        self.file_regex = file_regex
        self.include = include
        self.exclude = exclude
        self.handle_template_tags = handle_template_tags
        self.list_separator = list_separator
        self.config_keyword = config_keyword
        self.optimize_pabot = optimize_pabot
        self.kwargs = kwargs


class TestCaseData(DotDict):
    def __init__(
        self,
        test_case_name: str = "",
        arguments: dict | None = None,
        tags: list | None = None,
        documentation: str | None = None,
    ):
        super().__init__()
        self.test_case_name = test_case_name
        self.arguments = arguments if arguments else {}
        self.tags = tags
        self.documentation = documentation
