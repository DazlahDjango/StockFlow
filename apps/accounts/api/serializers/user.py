from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field

from apps.accounts.constants import Gender, UserStatus, UserType
from apps.accounts.models.user import User


class UserSerializer(serializers.ModelSerializer):
    display_name = serializers.SerializerMethodField()
    profile = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "display_name",
            "phone_number",
            "gender",
            "date_of_birth",
            "avatar",
            "user_type",
            "status",
            "is_active",
            "is_staff",
            "is_email_verified",
            "is_phone_verified",
            "is_mfa_enabled",
            "email_verified_at",
            "last_login_at",
            "last_activity_at",
            "timezone",
            "locale",
            "created_at",
            "updated_at",
            "profile",
            "permissions",
        )
        read_only_fields = fields

    def get_display_name(self, obj) -> str:
        return obj.get_display_name()

    @extend_schema_field(serializers.DictField(allow_null=True))
    def get_profile(self, obj) -> dict | None:
        from apps.accounts.api.serializers.profile import UserProfileSerializer
        profile = getattr(obj, "profile", None)
        if profile is None:
            return None
        return UserProfileSerializer(profile, context=self.context).data

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_permissions(self, obj) -> list[str]:
        actor = self.context.get("actor")
        if actor is None:
            return []
        if str(actor.user_id) != str(obj.id) and not actor.is_tenant_admin and not actor.is_platform_admin:
            return []
        from apps.accounts.services.authorization.permissions import PermissionService
        if str(actor.user_id) == str(obj.id):
            return PermissionService.to_public_set(actor.to_access_context())
        return []

    @staticmethod
    def snapshot(instance):
        if instance is None:
            return None
        return {
            "id": str(instance.id),
            "email": instance.email,
            "username": instance.username,
            "first_name": instance.first_name,
            "last_name": instance.last_name,
            "status": instance.status,
            "user_type": instance.user_type,
            "is_active": instance.is_active,
            "is_staff": instance.is_staff,
            "is_superuser": instance.is_superuser,
            "is_email_verified": instance.is_email_verified,
            "is_phone_verified": instance.is_phone_verified,
            "is_mfa_enabled": instance.is_mfa_enabled,
            "timezone": instance.timezone,
            "locale": instance.locale,
        }


class UserCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    username = serializers.CharField(max_length=32)
    password = serializers.CharField(write_only=True, min_length=12, max_length=128, trim_whitespace=False)
    first_name = serializers.CharField(max_length=64, required=False, allow_blank=True, default="")
    last_name = serializers.CharField(max_length=64, required=False, allow_blank=True, default="")
    phone_number = serializers.CharField(max_length=20, required=False, allow_blank=True, default="")
    user_type = serializers.ChoiceField(choices=UserType.choices, default=UserType.TENANT)

    def validate_email(self, value):
        from apps.accounts.validators import validate_email
        return validate_email(value)

    def validate_username(self, value):
        from apps.accounts.validators import validate_username
        return validate_username(value.strip().lower())

    def validate_password(self, value):
        from apps.accounts.validators import validate_password_strength
        validate_password_strength(value)
        return value

    def validate(self, attrs):
        if User.all_objects.by_email(attrs["email"]).exists():
            raise serializers.ValidationError({"email": "An account with this email already exists."})
        if User.all_objects.by_username(attrs["username"]).exists():
            raise serializers.ValidationError({"username": "This username is already taken."})
        return attrs


class UserUpdateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=64, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=64, required=False, allow_blank=True)
    phone_number = serializers.CharField(max_length=20, required=False, allow_blank=True)
    gender = serializers.ChoiceField(choices=Gender.choices, required=False, allow_blank=True)
    date_of_birth = serializers.DateField(required=False, allow_null=True)
    timezone = serializers.CharField(max_length=64, required=False)
    locale = serializers.CharField(max_length=16, required=False)
    status = serializers.ChoiceField(choices=UserStatus.choices, required=False)
    is_active = serializers.BooleanField(required=False)
    is_email_verified = serializers.BooleanField(required=False)

    def validate_phone_number(self, value):
        if not value:
            return value
        from apps.accounts.validators import validate_phone_number
        return validate_phone_number(value)

    def validate_timezone(self, value):
        if not value:
            return value
        from apps.accounts.validators import validate_timezone
        return validate_timezone(value)

    def validate_locale(self, value):
        if not value:
            return value
        from apps.accounts.validators import validate_locale
        return validate_locale(value)