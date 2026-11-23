from rest_framework import serializers

from apps.accounts.models.email_verification import EmailVerification


class EmailVerificationSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = EmailVerification
        fields = (
            "id",
            "user_id",
            "email",
            "status",
            "attempts",
            "expires_at",
            "verified_at",
            "created_at",
        )
        read_only_fields = fields

    @staticmethod
    def snapshot(instance):
        if instance is None:
            return None
        return {
            "id": str(instance.id),
            "user_id": str(instance.user_id),
            "email": instance.email,
            "status": instance.status,
            "attempts": instance.attempts,
            "expires_at": instance.expires_at.isoformat() if instance.expires_at else None,
        }


class EmailVerificationConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()


class EmailVerificationResendSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        from apps.accounts.validators import validate_email
        return validate_email(value)