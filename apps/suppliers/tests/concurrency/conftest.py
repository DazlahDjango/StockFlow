# apps/suppliers/tests/concurrency/conftest.py

import pytest
from django.db import connection

__all__ = ["pytest_collection_modifyitems"]


def pytest_collection_modifyitems(config, items):
    is_sqlite = connection.vendor == "sqlite"
    skip = pytest.mark.skip(
        reason="Concurrency tests require PostgreSQL; SQLite serializes at the database level and deadlocks."
    )
    for item in items:
        if "concurrency" in str(item.fspath):
            item.add_marker(pytest.mark.django_db(transaction=True))
            item.add_marker(pytest.mark.concurrency)
            if is_sqlite:
                item.add_marker(skip)

