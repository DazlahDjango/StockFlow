from rest_framework import serializers

from apps.tenants.constants import (
    TENANT_CONTACT_EMAIL_MAX_LENGTH,
    TENANT_CONTACT_PHONE_MAX_LENGTH,
    TENANT_COUNTRY_CODE_LENGTH,
    TENANT_CURRENCY_CODE_LENGTH,
    TENANT_LEGAL_NAME_MAX_LENGTH,
    TENANT_NAME_MAX_LENGTH,
    TENANT_SLUG_MAX_LENGTH,
    TENANT_TIMEZONE_MAX_LENGTH,
)
from apps.tenants.models import Tenant
from apps.tenants.validators import validate_country_code, validate_currency_code, validate_tenant_slug, validate_timezone


class TenantReadSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(read_only=True, required=False)
    owner_email = serializers.EmailField(source="owner.email", read_only=True)

    class Meta:
        model = Tenant
        fields = ("id", "slug", "name", "legal_name", "contact_email", "contact_phone", "country", "currency", "timezone", "status", "owner", "owner_email", "member_count", "created_at")
        read_only_fields = fields


class TenantCreateSerializer(serializers.Serializer):
    slug = serializers.CharField(max_length=TENANT_SLUG_MAX_LENGTH, validators=[validate_tenant_slug])
    name = serializers.CharField(max_length=TENANT_NAME_MAX_LENGTH)
    legal_name = serializers.CharField(max_length=TENANT_LEGAL_NAME_MAX_LENGTH, required=False, allow_blank=True)
    contact_email = serializers.EmailField(max_length=TENANT_CONTACT_EMAIL_MAX_LENGTH, required=False, allow_blank=True)
    contact_phone = serializers.CharField(max_length=TENANT_CONTACT_PHONE_MAX_LENGTH, required=False, allow_blank=True)
    country = serializers.CharField(max_length=TENANT_COUNTRY_CODE_LENGTH, required=False, allow_blank=True, validators=[validate_country_code])
    currency = serializers.CharField(max_length=TENANT_CURRENCY_CODE_LENGTH, required=False, allow_blank=True, validators=[validate_currency_code])
    timezone = serializers.CharField(max_length=TENANT_TIMEZONE_MAX_LENGTH, required=False, allow_blank=True, validators=[validate_timezone])

    def validate_slug(self, value):
        return value.strip().lower()

    def validate_country(self, value):
        return value.strip().upper() if value else value

    def validate_currency(self, value):
        return value.strip().upper() if value else value


class TenantUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=TENANT_NAME_MAX_LENGTH, required=False)
    legal_name = serializers.CharField(max_length=TENANT_LEGAL_NAME_MAX_LENGTH, required=False, allow_blank=True)
    contact_email = serializers.EmailField(max_length=TENANT_CONTACT_EMAIL_MAX_LENGTH, required=False, allow_blank=True)
    contact_phone = serializers.CharField(max_length=TENANT_CONTACT_PHONE_MAX_LENGTH, required=False, allow_blank=True)
    country = serializers.CharField(max_length=TENANT_COUNTRY_CODE_LENGTH, required=False, allow_blank=True, validators=[validate_country_code])
    currency = serializers.CharField(max_length=TENANT_CURRENCY_CODE_LENGTH, required=False, allow_blank=True, validators=[validate_currency_code])
    timezone = serializers.CharField(max_length=TENANT_TIMEZONE_MAX_LENGTH, required=False, allow_blank=True, validators=[validate_timezone])

    def to_internal_value(self, data):
        if isinstance(data, dict):
            unknown = set(data.keys()) - set(self.fields.keys())
            if unknown:
                raise serializers.ValidationError({field: ["Unknown field."] for field in sorted(unknown)})
        return super().to_internal_value(data)

    def validate_country(self, value):
        return value.strip().upper() if value else value

    def validate_currency(self, value):
        return value.strip().upper() if value else value

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("At least one field must be provided.")
        return attrs


class TenantTransferOwnershipSerializer(serializers.Serializer):
    membership_id = serializers.IntegerField(min_value=1)