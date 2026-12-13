import pytest
from io import BytesIO
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile

pytestmark = pytest.mark.django_db


def _fake_image():
    buf = BytesIO()
    Image.new("RGB", (200, 200), color=(100, 150, 200)).save(buf, format="JPEG")
    return SimpleUploadedFile("avatar.jpg", buf.getvalue(), content_type="image/jpeg")


class TestProfileView:
    def test_get_profile(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/me/profile/",
        )
        assert res.status_code == 200
        assert "display_name" in res.json()["data"]

    def test_patch_profile(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.patch(
            f"/api/t/{tenant.slug}/accounts/me/profile/",
            {"display_name": "New Name", "job_title": "CTO"},
            content_type="application/json",
        )
        assert res.status_code == 200
        assert res.json()["data"]["display_name"] == "New Name"


class TestAvatarView:
    def test_upload_avatar(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/me/avatar/",
            {"file": _fake_image()},
            format="multipart",
        )
        assert res.status_code == 200
        assert res.json()["data"]["avatar_url"]

    def test_remove_avatar(self, authenticated_tenant_client, tenant):
        authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/me/avatar/",
            {"file": _fake_image()},
            format="multipart",
        )
        res = authenticated_tenant_client.delete(
            f"/api/t/{tenant.slug}/accounts/me/avatar/",
        )
        assert res.status_code == 200