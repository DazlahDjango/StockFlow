from rest_framework import serializers

from apps.warehouse.constants import AssignmentRole, AssignmentStatus
from apps.warehouse.models import UserWarehouseAssignment


class AssignmentListSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.SerializerMethodField()

    class Meta:
        model = UserWarehouseAssignment
        fields = (
            "id", "warehouse_id", "user_id", "user_email", "user_name",
            "role", "status", "is_primary",
            "assigned_at", "revoked_at", "created_at", "updated_at",
        )
        read_only_fields = fields

    def get_user_name(self, obj):
        user = getattr(obj, "user", None)
        if user is None:
            return None
        full_name = f"{getattr(user, 'first_name', '')} {getattr(user, 'last_name', '')}".strip()
        return full_name or getattr(user, "email", None)


class AssignmentSerializer(serializers.ModelSerializer):
    tenant_id = serializers.UUIDField(read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.SerializerMethodField()

    class Meta:
        model = UserWarehouseAssignment
        fields = (
            "id", "tenant_id", "warehouse_id", "user_id", "user_email", "user_name",
            "role", "status", "is_primary", "notes",
            "assigned_at", "revoked_at",
            "created_at", "updated_at", "created_by", "updated_by",
        )
        read_only_fields = fields

    def get_user_name(self, obj):
        user = getattr(obj, "user", None)
        if user is None:
            return None
        full_name = f"{getattr(user, 'first_name', '')} {getattr(user, 'last_name', '')}".strip()
        return full_name or getattr(user, "email", None)


class AssignmentCreateSerializer(serializers.Serializer):
    user = serializers.UUIDField()
    role = serializers.ChoiceField(choices=AssignmentRole.choices, required=False, default=AssignmentRole.OPERATOR)
    is_primary = serializers.BooleanField(required=False, default=False)
    notes = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")


class AssignmentBulkAssignSerializer(serializers.Serializer):
    users = serializers.ListField(child=serializers.UUIDField(), allow_empty=False)
    role = serializers.ChoiceField(choices=AssignmentRole.choices, required=False, default=AssignmentRole.OPERATOR)
    notes = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")


class AssignmentUpdateRoleSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=AssignmentRole.choices)


class AssignmentActionSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")


class AssignmentRevokeSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")