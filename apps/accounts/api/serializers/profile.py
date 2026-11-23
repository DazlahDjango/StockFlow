from rest_framework import serializers

from apps.accounts.models.profile import UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = UserProfile
        fields = (
            "id",
            "user_id",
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
            "avatar_url",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    @staticmethod
    def snapshot(instance):
        if instance is None:
            return None
        return {
            "user_id": str(instance.user_id),
            "display_name": instance.display_name,
            "bio": instance.bio,
            "job_title": instance.job_title,
            "department": instance.department,
            "company_name": instance.company_name,
            "website": instance.website,
            "country": instance.country,
            "city": instance.city,
            "secondary_phone": instance.secondary_phone,
        }


class UserProfileUpdateSerializer(serializers.Serializer):
    display_name = serializers.CharField(max_length=64, required=False, allow_blank=True)
    bio = serializers.CharField(max_length=500, required=False, allow_blank=True)
    job_title = serializers.CharField(max_length=100, required=False, allow_blank=True)
    department = serializers.CharField(max_length=100, required=False, allow_blank=True)
    company_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    website = serializers.URLField(max_length=255, required=False, allow_blank=True)
    address_line_1 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    address_line_2 = serializers.CharField(max_length=255, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100, required=False, allow_blank=True)
    state = serializers.CharField(max_length=100, required=False, allow_blank=True)
    postal_code = serializers.CharField(max_length=32, required=False, allow_blank=True)
    country = serializers.CharField(max_length=64, required=False, allow_blank=True)
    secondary_phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    emergency_contact_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    emergency_contact_phone = serializers.CharField(max_length=20, required=False, allow_blank=True)

    def validate_secondary_phone(self, value):
        if not value:
            return value
        from apps.accounts.validators import validate_phone_number
        return validate_phone_number(value)

    def validate_emergency_contact_phone(self, value):
        if not value:
            return value
        from apps.accounts.validators import validate_phone_number
        return validate_phone_number(value)


class AvatarUploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, value):
        from apps.accounts.services.profile.avatar import AvatarService
        AvatarService.validate(uploaded_file=value)
        return value