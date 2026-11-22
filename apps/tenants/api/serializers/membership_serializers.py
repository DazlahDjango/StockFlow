from rest_framework import serializers

from apps.common.constants import UserRole
from apps.tenants.models import TenantMembership


class MembershipReadSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_full_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = TenantMembership
        fields = ("id", "user", "user_email", "user_full_name", "role", "status", "is_active", "invited_at", "accepted_at", "suspended_at", "removed_at", "created_at")
        read_only_fields = fields


class MembershipInviteSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role = serializers.ChoiceField(choices=UserRole.choices)

    def validate_email(self, value):
        return value.strip().lower()


class MembershipChangeRoleSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=UserRole.choices)