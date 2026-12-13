from rest_framework import serializers


class InvitationSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    role_id = serializers.SerializerMethodField()
    status = serializers.CharField(read_only=True)
    invited_by = serializers.UUIDField(read_only=True, allow_null=True)
    expires_at = serializers.DateTimeField(read_only=True)
    accepted_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)

    @staticmethod
    def snapshot(instance):
        if instance is None:
            return None
        return {
            "id": str(getattr(instance, "id", "")),
            "tenant_id": str(getattr(instance, "tenant_id", "")),
            "email": getattr(instance, "email", ""),
            "role_id": str(InvitationSerializer._role_id_for(instance) or ""),
            "status": getattr(instance, "status", ""),
            "expires_at": getattr(instance, "expires_at", None).isoformat() if getattr(instance, "expires_at", None) else None,
        }

    def get_role_id(self, instance):
        return self._role_id_for(instance)

    @staticmethod
    def _role_id_for(instance):
        from apps.accounts.services.registration.invitation import InvitationService
        return InvitationService.role_id_for(instance)

class InvitationSendSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role_id = serializers.UUIDField(required=False, allow_null=True)

    def validate_email(self, value):
        from apps.accounts.validators import validate_email
        return validate_email(value)


class InvitationAcceptSerializer(serializers.Serializer):
    token = serializers.CharField()
    email = serializers.EmailField()

    def validate_email(self, value):
        from apps.accounts.validators import validate_email
        return validate_email(value)


class InvitationRevokeSerializer(serializers.Serializer):
    invitation_id = serializers.IntegerField(min_value=1)