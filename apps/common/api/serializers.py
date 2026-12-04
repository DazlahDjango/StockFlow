from rest_framework import serializers
from apps.common.models.audit import AuditEvent


class AuditEventSerializer(serializers.ModelSerializer):
    actor_email = serializers.EmailField(source="actor.email", read_only=True, allow_null=True)

    class Meta:
        model = AuditEvent
        fields = [
            "id", "tenant", "actor", "actor_email", "action", 
            "target_type", "target_id", "before", "after", 
            "metadata", "actor_ip", "user_agent", "created_at"
        ]
        read_only_fields = fields