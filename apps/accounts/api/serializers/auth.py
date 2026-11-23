from rest_framework import serializers

from apps.accounts.models.user import User


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    device_id = serializers.CharField(max_length=128, required=False, allow_blank=True, default="")

    def validate_email(self, value):
        from apps.accounts.validators import validate_email
        return validate_email(value)


class RefreshTokenSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class LogoutSerializer(serializers.Serializer):
    all_sessions = serializers.BooleanField(default=False)


class LoginResponseSerializer(serializers.Serializer):
    mfa_required = serializers.BooleanField()
    tokens = serializers.DictField(required=False)
    session = serializers.DictField(required=False)
    user = serializers.DictField(required=False)
    mfa_token = serializers.CharField(required=False, allow_blank=True)


class MFALoginVerifySerializer(serializers.Serializer):
    mfa_token = serializers.CharField()
    code = serializers.CharField(min_length=6, max_length=10)
    device_id = serializers.CharField(max_length=128, required=False, allow_blank=True, default="")

class LockoutCheckSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        from apps.accounts.validators import validate_email
        return validate_email(value)