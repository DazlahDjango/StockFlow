from django.db import transaction

from apps.accounts.exceptions import NotFoundError
from apps.accounts.models.profile import UserProfile


class UserProfileService:
    @staticmethod
    @transaction.atomic
    def get_or_create(*, user):
        profile, _ = UserProfile.objects.get_or_create(user=user)
        return profile

    @staticmethod
    def get(*, user):
        profile = UserProfile.objects.by_user(user).alive().first()
        if profile is None:
            return UserProfileService.get_or_create(user=user)
        return profile

    @staticmethod
    @transaction.atomic
    def update(*, user, data, updated_by=None):
        profile = UserProfileService.get(user=user)
        allowed = {
            "display_name",
            "bio",
            "job_title",
            "department",
            "company_name",
            "website",
            "address_line_1",
            "address_line_2",
            "city",
            "state",
            "postal_code",
            "country",
            "secondary_phone",
            "emergency_contact_name",
            "emergency_contact_phone",
            "metadata",
        }
        changed = []
        for field in allowed:
            if field in data:
                setattr(profile, field, data[field])
                changed.append(field)
        if updated_by is not None and "updated_by" not in changed:
            profile.updated_by = updated_by
            changed.append("updated_by")
        if changed:
            profile.save(update_fields=list(set(changed)) + ["updated_at"])
        return profile

    @staticmethod
    @transaction.atomic
    def clear_avatar(*, user):
        profile = UserProfileService.get(user=user)
        if profile.avatar_url:
            profile.avatar_url = ""
            profile.save(update_fields=["avatar_url", "updated_at"])
        return profile

    @staticmethod
    @transaction.atomic
    def delete(*, user, deleted_by=None):
        profile = UserProfile.objects.by_user(user).alive().first()
        if profile is None:
            raise NotFoundError(message="Profile not found.")
        profile.soft_delete(by=deleted_by or user)
        return profile