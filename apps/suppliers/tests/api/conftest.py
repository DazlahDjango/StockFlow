# apps/suppliers/tests/api/conftest.py

import pytest

__all__ = [
    "suppliers_url",
    "contacts_url",
    "addresses_url",
    "documents_url",
    "categories_url",
    "bank_accounts_url",
    "notes_url",
    "settings_url",
    "quotas_url",
    "io_url",
    "lookup_url",
]


@pytest.fixture
def suppliers_url(tenant):
    return f"/api/t/{tenant.slug}/suppliers/suppliers/"


@pytest.fixture
def contacts_url(tenant, supplier):
    return f"/api/t/{tenant.slug}/suppliers/suppliers/{supplier.pk}/contacts/"


@pytest.fixture
def addresses_url(tenant, supplier):
    return f"/api/t/{tenant.slug}/suppliers/suppliers/{supplier.pk}/addresses/"


@pytest.fixture
def documents_url(tenant, supplier):
    return f"/api/t/{tenant.slug}/suppliers/suppliers/{supplier.pk}/documents/"


@pytest.fixture
def categories_url(tenant):
    return f"/api/t/{tenant.slug}/suppliers/categories/"


@pytest.fixture
def bank_accounts_url(tenant, supplier):
    return f"/api/t/{tenant.slug}/suppliers/suppliers/{supplier.pk}/bank-accounts/"


@pytest.fixture
def notes_url(tenant, supplier):
    return f"/api/t/{tenant.slug}/suppliers/suppliers/{supplier.pk}/notes/"


@pytest.fixture
def settings_url(tenant):
    return f"/api/t/{tenant.slug}/suppliers/settings/"


@pytest.fixture
def quotas_url(tenant):
    return f"/api/t/{tenant.slug}/suppliers/quotas/"


@pytest.fixture
def io_url(tenant):
    return f"/api/t/{tenant.slug}/suppliers/io/"


@pytest.fixture
def lookup_url(tenant):
    return f"/api/t/{tenant.slug}/suppliers/lookup/"