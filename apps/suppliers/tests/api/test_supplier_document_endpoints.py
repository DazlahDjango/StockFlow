# apps/suppliers/tests/api/test_supplier_document_endpoints.py

from django.core.files.uploadedfile import SimpleUploadedFile

__all__ = [
    "test_list_documents",
    "test_upload_document_endpoint",
    "test_retrieve_document",
    "test_update_document_metadata_endpoint",
    "test_partial_update_document",
    "test_delete_document_endpoint",
    "test_restore_document_endpoint",
    "test_approve_document_endpoint",
    "test_reject_document_endpoint",
    "test_expire_document_endpoint",
    "test_verify_document_endpoint",
    "test_replace_document_endpoint",
    "test_download_document_endpoint",
    "test_document_not_found",
]


def _file():
    return SimpleUploadedFile("contract.txt", b"contract-content", content_type="text/plain")


def test_list_documents(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.get(documents_url)
    assert response.status_code == 200


def test_upload_document_endpoint(api_client_for, owner_user, documents_url):
    client = api_client_for(owner_user)
    response = client.post(
        documents_url,
        {"title": "Uploaded Contract", "document_type": "contract", "file": _file()},
        format="multipart",
    )
    assert response.status_code == 201


def test_retrieve_document(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.get(f"{documents_url}{supplier_document.pk}/")
    assert response.status_code == 200


def test_update_document_metadata_endpoint(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.put(f"{documents_url}{supplier_document.pk}/", {"title": "Renamed"}, format="json")
    assert response.status_code == 200
    assert response.data["title"] == "Renamed"


def test_partial_update_document(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.patch(f"{documents_url}{supplier_document.pk}/", {"title": "Patched"}, format="json")
    assert response.status_code == 200


def test_delete_document_endpoint(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.delete(f"{documents_url}{supplier_document.pk}/")
    assert response.status_code == 204


def test_restore_document_endpoint(api_client_for, owner_user, documents_url, supplier_document):
    supplier_document.soft_delete()
    client = api_client_for(owner_user)
    response = client.post(f"{documents_url}{supplier_document.pk}/restore/", format="json")
    assert response.status_code == 200


def test_approve_document_endpoint(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.post(f"{documents_url}{supplier_document.pk}/approve/", format="json")
    assert response.status_code == 200
    assert response.data["status"] == "approved"


def test_reject_document_endpoint(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.post(f"{documents_url}{supplier_document.pk}/reject/", {"reason": "Blurry"}, format="json")
    assert response.status_code == 200
    assert response.data["status"] == "rejected"


def test_expire_document_endpoint(api_client_for, owner_user, documents_url, supplier_document):
    from django.utils import timezone
    supplier_document.status = "approved"
    supplier_document.expires_at = timezone.now().date() - timezone.timedelta(days=1)
    supplier_document.save()
    client = api_client_for(owner_user)
    response = client.post(f"{documents_url}{supplier_document.pk}/expire/", format="json")
    assert response.status_code == 200


def test_verify_document_endpoint(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.post(f"{documents_url}{supplier_document.pk}/verify/", format="json")
    assert response.status_code == 200
    assert response.data["is_verified"] is True


def test_replace_document_endpoint(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.post(
        f"{documents_url}{supplier_document.pk}/replace/",
        {"title": "Contract v2", "file": _file()},
        format="multipart",
    )
    assert response.status_code == 200


def test_download_document_endpoint(api_client_for, owner_user, documents_url, supplier_document):
    client = api_client_for(owner_user)
    response = client.get(f"{documents_url}{supplier_document.pk}/download/")
    assert response.status_code == 200
    assert "url" in response.data


def test_document_not_found(api_client_for, owner_user, documents_url):
    client = api_client_for(owner_user)
    response = client.get(f"{documents_url}999999999/")
    assert response.status_code == 404