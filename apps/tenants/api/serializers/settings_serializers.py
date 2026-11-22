from decimal import Decimal

from rest_framework import serializers

from apps.tenants.constants import TENANT_CURRENCY_CODE_LENGTH, TENANT_TIMEZONE_MAX_LENGTH
from apps.tenants.models import TenantSettings
from apps.tenants.validators import validate_currency_code, validate_timezone


_EDITABLE_FIELDS = (
    "allow_negative_stock",
    "require_po_approval",
    "require_stock_adjustment_reason",
    "default_warehouse_code",
    "po_approval_threshold",
    "timezone",
    "currency",
    "locale",
)


class SettingsReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = TenantSettings
        fields = _EDITABLE_FIELDS + ("created_at", "updated_at")
        read_only_fields = fields


class SettingsUpdateSerializer(serializers.Serializer):
    allow_negative_stock = serializers.BooleanField(required=False)
    require_po_approval = serializers.BooleanField(required=False)
    require_stock_adjustment_reason = serializers.BooleanField(required=False)
    default_warehouse_code = serializers.CharField(max_length=32, required=False, allow_blank=True)
    po_approval_threshold = serializers.DecimalField(max_digits=14, decimal_places=2, required=False, allow_null=True, min_value=Decimal("0"))
    timezone = serializers.CharField(max_length=TENANT_TIMEZONE_MAX_LENGTH, required=False, allow_blank=True, validators=[validate_timezone])
    currency = serializers.CharField(max_length=TENANT_CURRENCY_CODE_LENGTH, required=False, allow_blank=True, validators=[validate_currency_code])
    locale = serializers.CharField(max_length=16, required=False, allow_blank=True)

    def validate_currency(self, value):
        return value.strip().upper() if value else value

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("At least one field must be provided.")
        return attrs


class SettingsResetSerializer(serializers.Serializer):
    fields = serializers.ListField(child=serializers.ChoiceField(choices=list(_EDITABLE_FIELDS)), required=False, allow_empty=False)