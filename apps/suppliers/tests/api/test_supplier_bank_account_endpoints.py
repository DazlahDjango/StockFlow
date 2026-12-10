# apps/suppliers/tests/api/test_supplier_bank_account_endpoints.py

__all__ = [
    "test_list_bank_accounts",
    "test_create_bank_account_endpoint",
    "test_retrieve_bank_account",
    "test_update_bank_account_endpoint",
    "test_partial_update_bank_account",
    "test_delete_bank_account_endpoint",
    "test_restore_bank_account_endpoint",
    "test_set_primary_bank_account_endpoint",
    "test_unset_primary_bank_account_endpoint",
    "test_verify_bank_account_endpoint",
    "test_sensitive_bank_account_endpoint",
    "test_bank_account_not_found",
]


def _payload():
    return {
        "account_name": "Ops Account",
        "account_holder": "Vendor Ltd.",
        "account_number": "9988776655443322",
        "currency": "KES",
    }


def test_list_bank_accounts(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    client = api_client_for(owner_user)
    response = client.get(bank_accounts_url)
    assert response.status_code == 200


def test_create_bank_account_endpoint(api_client_for, owner_user, bank_accounts_url):
    client = api_client_for(owner_user)
    response = client.post(bank_accounts_url, _payload(), format="json")
    assert response.status_code == 201


def test_retrieve_bank_account(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    client = api_client_for(owner_user)
    response = client.get(f"{bank_accounts_url}{supplier_bank_account.pk}/")
    assert response.status_code == 200


def test_update_bank_account_endpoint(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    client = api_client_for(owner_user)
    response = client.put(
        f"{bank_accounts_url}{supplier_bank_account.pk}/",
        {
            "account_name": "Updated",
            "account_holder": "Vendor Ltd.",
            "account_number": supplier_bank_account.account_number,
            "currency": "KES",
        },
        format="json",
    )
    assert response.status_code == 200


def test_partial_update_bank_account(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    client = api_client_for(owner_user)
    response = client.patch(f"{bank_accounts_url}{supplier_bank_account.pk}/", {"bank_name": "New Bank"}, format="json")
    assert response.status_code == 200


def test_delete_bank_account_endpoint(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    client = api_client_for(owner_user)
    response = client.delete(f"{bank_accounts_url}{supplier_bank_account.pk}/")
    assert response.status_code == 204


def test_restore_bank_account_endpoint(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    supplier_bank_account.soft_delete()
    client = api_client_for(owner_user)
    response = client.post(f"{bank_accounts_url}{supplier_bank_account.pk}/restore/", format="json")
    assert response.status_code == 200


def test_set_primary_bank_account_endpoint(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    client = api_client_for(owner_user)
    response = client.post(f"{bank_accounts_url}{supplier_bank_account.pk}/primary/set/", format="json")
    assert response.status_code == 200
    assert response.data["is_primary"] is True


def test_unset_primary_bank_account_endpoint(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    supplier_bank_account.is_primary = True
    supplier_bank_account.save()
    client = api_client_for(owner_user)
    response = client.post(f"{bank_accounts_url}{supplier_bank_account.pk}/primary/unset/", format="json")
    assert response.status_code == 200


def test_verify_bank_account_endpoint(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    client = api_client_for(owner_user)
    response = client.post(f"{bank_accounts_url}{supplier_bank_account.pk}/verify/", format="json")
    assert response.status_code == 200
    assert response.data["is_verified"] is True


def test_sensitive_bank_account_endpoint(api_client_for, owner_user, bank_accounts_url, supplier_bank_account):
    client = api_client_for(owner_user)
    response = client.get(f"{bank_accounts_url}{supplier_bank_account.pk}/sensitive/")
    assert response.status_code == 200
    assert response.data["account_number"] == supplier_bank_account.account_number


def test_bank_account_not_found(api_client_for, owner_user, bank_accounts_url):
    client = api_client_for(owner_user)
    response = client.get(f"{bank_accounts_url}999999999/")
    assert response.status_code == 404