# apps/reporting/tests/services/_helpers.py
"""Helpers for overriding one provider function inside a test without taking the whole fake."""
from contextlib import contextmanager

__all__ = ["patched_provider"]


@contextmanager
def patched_provider(app_name, function_name, replacement):
    from apps.reporting.services.data import accounts, catalog, inventory, procurement, reporting, sales, suppliers, tenants, warehouse
    module_map = {
        "accounts": accounts, "tenants": tenants, "catalog": catalog,
        "warehouse": warehouse, "suppliers": suppliers, "procurement": procurement,
        "inventory": inventory, "sales": sales, "reporting": reporting,
    }
    module = module_map[app_name]
    original = getattr(module, function_name)
    setattr(module, function_name, replacement)
    try:
        yield
    finally:
        setattr(module, function_name, original)