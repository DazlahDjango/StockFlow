from .registry import CONTRACTS, describe_contract, register_contract
from . import accounts  # noqa: F401 — registers the accounts contract on import


__all__ = ["CONTRACTS", "describe_contract", "register_contract"]