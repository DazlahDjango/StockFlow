# apps/sales/api/serializers/sales_policy.py

from rest_framework import serializers

from apps.sales.api.serializers.base import ActorContextMixin, TenantScopedSerializerMixin
from apps.sales.constants import SalesConfigKey
from apps.sales.models import SalesPolicy

__all__ = [
    "SalesPolicyListSerializer",
    "SalesPolicyDetailSerializer",
    "SalesPolicyUpdateSerializer",
]


class SalesPolicyListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = SalesPolicy
        fields = (
            "id",
            "key",
            "group",
            "is_enabled",
            "is_required",
            "is_overridable",
            "overridden_at",
            "updated_at",
        )
        read_only_fields = fields


class SalesPolicyDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = SalesPolicy
        fields = (
            "id",
            "tenant_id",
            "key",
            "value",
            "group",
            "description",
            "is_enabled",
            "is_required",
            "is_overridable",
            "overridden_by_id",
            "overridden_at",
            "created_at",
            "updated_at",
            "created_by_id",
            "updated_by_id",
        )
        read_only_fields = fields


class SalesPolicyUpdateSerializer(ActorContextMixin, serializers.Serializer):
    key = serializers.ChoiceField(choices=SalesConfigKey.choices)
    value = serializers.JSONField()
    is_enabled = serializers.BooleanField(required=False)
    is_required = serializers.BooleanField(required=False)
    is_overridable = serializers.BooleanField(required=False)
    description = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        from apps.sales.validators import validate_config_value
        from django.core.exceptions import ValidationError as DjangoValidationError
        try:
            validate_config_value(attrs["key"], attrs.get("value"))
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"value": list(exc.messages)})
        return attrs

    def update(self, instance, validated_data):
        from django.utils import timezone
        from apps.sales.access.assertions import SalesAssertions
        from apps.sales.access.policies import SalesPolicyCode
        from apps.sales.services.sales_audit.sales_audit import SalesAudit
        actor = self.get_actor()
        if actor is None:
            raise serializers.ValidationError("Authenticated actor is required.")
        SalesAssertions.assert_policy(actor, SalesPolicyCode.POLICY_EDIT)
        SalesAssertions.assert_policy_record_in_tenant(actor, instance)
        if not instance.is_overridable and not getattr(actor, "is_platform_admin", False):
            raise serializers.ValidationError("This policy cannot be overridden.")
        request = self.context.get("request")
        before = {field.name: getattr(instance, field.name) for field in instance._meta.concrete_fields}
        instance.value = validated_data.get("value", instance.value)
        if "is_enabled" in validated_data:
            instance.is_enabled = validated_data["is_enabled"]
        if "is_required" in validated_data:
            instance.is_required = validated_data["is_required"]
        if "is_overridable" in validated_data:
            instance.is_overridable = validated_data["is_overridable"]
        if "description" in validated_data:
            instance.description = validated_data["description"]
        instance.overridden_by_id = getattr(actor, "user_id", None)
        instance.overridden_at = timezone.now()
        instance.updated_by_id = getattr(actor, "user_id", None)
        instance.save()
        SalesAudit.record_policy(policy=instance, actor=getattr(actor, "user_id", None), event_code="sales.policy_updated", before=before, request=request)
        return instance