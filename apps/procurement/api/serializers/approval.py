from rest_framework import serializers

from apps.procurement.constants import ApprovalDecision
from apps.procurement.models import Approval
from apps.procurement.validators import validate_approval_note


class ApprovalDecisionInputSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(choices=ApprovalDecision.choices)
    note = serializers.CharField(required=False, allow_blank=True, validators=[validate_approval_note])


class ApprovalListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Approval
        fields = (
            "id",
            "target_type",
            "target_id",
            "step_order",
            "status",
            "decision",
            "required_role",
            "assigned_to",
            "decided_by",
            "due_at",
            "decided_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ApprovalSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    note = serializers.CharField(required=False, allow_blank=True, validators=[validate_approval_note])

    class Meta:
        model = Approval
        fields = (
            "id",
            "target_type",
            "target_id",
            "step_order",
            "status",
            "decision",
            "required_role",
            "assigned_to",
            "decided_by",
            "note",
            "due_at",
            "decided_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "target_type",
            "target_id",
            "step_order",
            "status",
            "decision",
            "decided_by",
            "decided_at",
            "created_at",
            "updated_at",
        )