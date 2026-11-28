"""Calls the template name resolution of DataDriver with edge cases."""

from robot.utils import DotDict

from DataDriver import DataDriver

ARGS = {
    "${ARGS}": DotDict(SYSTEM_ID="id1", CATEGORY="catA"),
    "${plain}": "p1",
}


def resolve_template_name(name: str) -> str:
    return DataDriver._resolve_template_name(name, dict(ARGS))


def resolve_custom_reader_name(name: str) -> str:
    """Custom readers may use keys that are no variable names."""
    return DataDriver._resolve_template_name(name, {"fooarg": 1})
