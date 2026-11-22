CONTRACTS: dict = {}


def register_contract(name, *, description, assertions):
    if not callable(assertions):
        raise TypeError("assertions must be callable.")
    CONTRACTS[name] = {"description": description, "assertions": assertions}


def describe_contract(name):
    entry = CONTRACTS.get(name)
    if entry is None:
        return None
    return {"name": name, "description": entry["description"]}