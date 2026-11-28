"""Uses DataDriver.search like custom readers written for DataDriver <= 1.11 do."""

import warnings


def old_search_api_results() -> dict:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        from DataDriver.search import VariableIterator, search_variable  # noqa: PLC0415

    scalar = search_variable("${user}[name]")
    list_var = search_variable("@{list}")
    list_item = search_variable("@{list}[0]")
    dict_var = search_variable("&{dict}")
    text = search_variable("no variable")
    return {
        "deprecation_warning": any(issubclass(w.category, DeprecationWarning) for w in caught),
        # properties, not methods (RF's own VariableMatch has methods)
        "scalar": (scalar.is_variable, scalar.base, list(scalar.items), scalar.name),
        "list": (list_var.is_variable, list_var.is_list_variable, list_var.is_dict_variable),
        "list_item_is_list": list_item.is_list_variable,
        "dict": (dict_var.is_dict_variable, dict_var.is_list_variable),
        "text": (bool(text), text.is_variable),
        "parts": [(m.before, m.match, m.after) for m in [search_variable("a ${x} b")]],
        "iterator": [(before, match) for before, match, _ in VariableIterator("a ${x} b @{y}")],
    }
