import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
from PIL import Image

from apps.accounts.exceptions import NotFoundError
from apps.accounts.services.profile.profile_manager import UserProfileService
from apps.accounts.services.profile.avatar import AvatarService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestUserProfileService:
    def test_get_creates_profile_if_missing(self):
        user = UserFactory()
        profile = UserProfileService.get(user=user)
        assert profile.user_id == user.id

    def test_update_sets_fields(self):
        user = UserFactory()
        profile = UserProfileService.update(
            user=user,
            data={"display_name": "New Name", "job_title": "CTO"},
            updated_by=user,
        )
        assert profile.display_name == "New Name"
        assert profile.job_title == "CTO"

    def test_delete_soft_deletes(self):
        user = UserFactory()
        UserProfileService.get(user=user)
        UserProfileService.delete(user=user, deleted_by=user)
        from apps.accounts.models import UserProfile
        assert UserProfile.objects.by_user(user).alive().first() is None


class TestAvatarService:
    def _fake_image(self):
        buf = BytesIO()
        Image.new("RGB", (200, 200), color=(100, 150, 200)).save(buf, format="JPEG")
        return SimpleUploadedFile("avatar.jpg", buf.getvalue(), content_type="image/jpeg")

    def test_upload_stores_webp_and_updates_user(self):
        user = UserFactory()
        result = AvatarService.upload(user=user, uploaded_file=self._fake_image(), updated_by=user)
        assert result["avatar_url"]
        user.refresh_from_db()
        assert user.avatar is not None

    def test_upload_rejects_non_image(self):
        user = UserFactory()
        fake = SimpleUploadedFile("text.txt", b"not an image", content_type="text/plain")
        from apps.accounts.exceptions import ValidationError
        with pytest.raises(ValidationError):
            AvatarService.upload(user=user, uploaded_file=fake)

    def test_remove_clears_avatar(self):
        user = UserFactory()
        AvatarService.upload(user=user, uploaded_file=self._fake_image(), updated_by=user)
        AvatarService.remove(user=user, updated_by=user)
        user.refresh_from_db()
        assert not user.avatar