from rest_framework import serializers

from apps.tenants.models import TenantInvitation


class InvitationReadSerializer(serializers.ModelSerializer):
    invited_by_email = serializers.EmailField(source="invited_by.email", read_only=True, allow_null=True)
    accepted_by_email = serializers.EmailField(source="accepted_by.email", read_only=True, allow_null=True)

    class Meta:
        model = TenantInvitation
        fields = ("id", "email", "role", "status", "invited_by", "invited_by_email", "accepted_by", "accepted_by_email", "expires_at", "accepted_at", "declined_at", "revoked_at", "expired_at", "created_at")
        read_only_fields = fields


class InvitationAcceptSerializer(serializers.Serializer):
    token = serializers.CharField(min_length=16, max_length=128, trim_whitespace=True)


class InvitationDeclineSerializer(serializers.Serializer):
    token = serializers.CharField(min_length=16, max_length=128, trim_whitespace=True)


class InvitationRevokeSerializer(serializers.Serializer):
    invitation_id = serializers.IntegerField(min_value=1)