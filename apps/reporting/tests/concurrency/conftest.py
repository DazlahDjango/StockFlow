# apps/reporting/tests/concurrency/conftest.py
import threading

import pytest

__all__ = []


def _run_concurrent(tasks):
    from django.db import connections
    results = [None] * len(tasks)
    errors = [None] * len(tasks)

    def run(i):
        try:
            results[i] = tasks[i]()
        except Exception as exc:
            errors[i] = exc
        finally:
            connections.close_all()

    threads = [threading.Thread(target=run, args=(i,)) for i in range(len(tasks))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results, errors


@pytest.fixture
def run_concurrent():
    return _run_concurrent


@pytest.fixture
def override_provider(monkeypatch):
    def _override(app_name, function_name, fn):
        from apps.reporting.services.data import (
            accounts,
            catalog,
            inventory,
            procurement,
            reporting,
            sales,
            suppliers,
            tenants,
            warehouse,
        )

        modules = {
            "accounts": accounts,
            "catalog": catalog,
            "inventory": inventory,
            "procurement": procurement,
            "reporting": reporting,
            "sales": sales,
            "suppliers": suppliers,
            "tenants": tenants,
            "warehouse": warehouse,
        }
        monkeypatch.setattr(modules[app_name], function_name, fn, raising=False)

    return _override