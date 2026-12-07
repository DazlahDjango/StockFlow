from rest_framework import serializers

from apps.procurement.constants import SequenceResetPolicy, SequenceScope
from apps.procurement.models import Sequence
from apps.procurement.validators import validate_sequence_padding, validate_sequence_prefix, validate_sequence_step


class SequenceSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    scope = serializers.ChoiceField(choices=SequenceScope.choices)
    reset_policy = serializers.ChoiceField(choices=SequenceResetPolicy.choices, required=False)
    prefix = serializers.CharField(max_length=16, validators=[validate_sequence_prefix])
    padding = serializers.IntegerField(required=False, validators=[validate_sequence_padding])
    step = serializers.IntegerField(required=False, validators=[validate_sequence_step])

    class Meta:
        model = Sequence
        fields = (
            "id",
            "scope",
            "name",
            "prefix",
            "padding",
            "step",
            "next_value",
            "reset_policy",
            "last_reset_at",
            "is_active",
            "metadata",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "next_value", "last_reset_at", "created_at", "updated_at")