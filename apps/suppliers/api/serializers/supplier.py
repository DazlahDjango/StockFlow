# apps/suppliers/api/serializers/supplier.py

from rest_framework import serializers

from apps.suppliers.api.serializers.base import SupplierSoftDeleteSerializer, SupplierTimestampedSerializer
from apps.suppliers.constants import (
    SUPPLIER_CODE_MAX_LENGTH,
    SUPPLIER_COUNTRY_MAX_LENGTH,
    SUPPLIER_CURRENCY_MAX_LENGTH,
    SUPPLIER_DESCRIPTION_MAX_LENGTH,
    SUPPLIER_EMAIL_MAX_LENGTH,
    SUPPLIER_LANGUAGE_MAX_LENGTH,
    SUPPLIER_LEGAL_NAME_MAX_LENGTH,
    SUPPLIER_NAME_MAX_LENGTH,
    SUPPLIER_NOTES_MAX_LENGTH,
    SUPPLIER_PHONE_MAX_LENGTH,
    SUPPLIER_REGISTRATION_NUMBER_MAX_LENGTH,
    SUPPLIER_SLUG_MAX_LENGTH,
    SUPPLIER_TAX_ID_MAX_LENGTH,
    SUPPLIER_TIMEZONE_MAX_LENGTH,
    SUPPLIER_VAT_NUMBER_MAX_LENGTH,
    SUPPLIER_WEBSITE_MAX_LENGTH,
    SupplierPaymentTerm,
    SupplierRiskLevel,
    SupplierStatus,
    SupplierType,
)
from apps.suppliers.models import Supplier
from apps.suppliers.services.helpers import coerce_bool, coerce_dict, coerce_list, coerce_str
from apps.suppliers.validators import (
    normalize_slug,
    validate_supplier_custom_fields,
    validate_supplier_tags,
)

__all__ = [
    "SupplierBulkUpdateSerializer",
    "SupplierBlockSerializer",
    "SupplierCapabilitySerializer",
    "SupplierCategoryLinkSerializer",
    "SupplierCreateSerializer",
    "SupplierDetailSerializer",
    "SupplierListSerializer",
    "SupplierMetadataSerializer",
    "SupplierStatusUpdateSerializer",
    "SupplierTagSerializer",
    "SupplierUpdateSerializer",
]


class SupplierCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=SUPPLIER_NAME_MAX_LENGTH)
    legal_name = serializers.CharField(max_length=SUPPLIER_LEGAL_NAME_MAX_LENGTH, required=False, allow_blank=True, default="")
    slug = serializers.CharField(max_length=SUPPLIER_SLUG_MAX_LENGTH, required=False, allow_blank=True)
    code = serializers.CharField(max_length=SUPPLIER_CODE_MAX_LENGTH, required=False, allow_blank=True)
    type = serializers.ChoiceField(choices=SupplierType.choices, required=False)
    status = serializers.ChoiceField(choices=SupplierStatus.choices, required=False)
    risk_level = serializers.ChoiceField(choices=SupplierRiskLevel.choices, required=False)
    payment_term = serializers.ChoiceField(choices=SupplierPaymentTerm.choices, required=False)
    email = serializers.EmailField(max_length=SUPPLIER_EMAIL_MAX_LENGTH, required=False, allow_blank=True, default="")
    phone = serializers.CharField(max_length=SUPPLIER_PHONE_MAX_LENGTH, required=False, allow_blank=True, default="")
    website = serializers.URLField(max_length=SUPPLIER_WEBSITE_MAX_LENGTH, required=False, allow_blank=True, default="")
    tax_id = serializers.CharField(max_length=SUPPLIER_TAX_ID_MAX_LENGTH, required=False, allow_blank=True, default="")
    vat_number = serializers.CharField(max_length=SUPPLIER_VAT_NUMBER_MAX_LENGTH, required=False, allow_blank=True, default="")
    registration_number = serializers.CharField(max_length=SUPPLIER_REGISTRATION_NUMBER_MAX_LENGTH, required=False, allow_blank=True, default="")
    currency = serializers.CharField(max_length=SUPPLIER_CURRENCY_MAX_LENGTH, required=False)
    country = serializers.CharField(max_length=SUPPLIER_COUNTRY_MAX_LENGTH, required=False)
    language = serializers.CharField(max_length=SUPPLIER_LANGUAGE_MAX_LENGTH, required=False)
    timezone = serializers.CharField(max_length=SUPPLIER_TIMEZONE_MAX_LENGTH, required=False)
    description = serializers.CharField(max_length=SUPPLIER_DESCRIPTION_MAX_LENGTH, required=False, allow_blank=True, default="")
    notes = serializers.CharField(max_length=SUPPLIER_NOTES_MAX_LENGTH, required=False, allow_blank=True, default="")
    tags = serializers.ListField(child=serializers.CharField(), required=False)
    capabilities = serializers.ListField(child=serializers.CharField(), required=False)
    custom_fields = serializers.DictField(required=False)
    credit_limit = serializers.DecimalField(max_digits=18, decimal_places=2, required=False, allow_null=True)
    lead_time_days = serializers.IntegerField(required=False, allow_null=True, min_value=0)
    is_preferred = serializers.BooleanField(required=False)
    category_ids = serializers.ListField(child=serializers.UUIDField(), required=False)

    def validate(self, attrs):
        data = dict(attrs)
        if "slug" not in data or not data.get("slug"):
            data["slug"] = normalize_slug(data.get("name") or "")
        if "tags" in data:
            data["tags"] = validate_supplier_tags(data["tags"])
        if "custom_fields" in data:
            data["custom_fields"] = validate_supplier_custom_fields(data["custom_fields"])
        return data


class SupplierUpdateSerializer(SupplierCreateSerializer):
    name = serializers.CharField(max_length=SUPPLIER_NAME_MAX_LENGTH, required=False)
    code = serializers.CharField(max_length=SUPPLIER_CODE_MAX_LENGTH, required=False, allow_blank=True)


class SupplierBulkUpdateSerializer(serializers.Serializer):
    updates = serializers.ListField(child=serializers.DictField(), allow_empty=False)


class SupplierStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=SupplierStatus.choices)
    reason = serializers.CharField(required=False, allow_blank=True, default="")


class SupplierBlockSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, default="")


class SupplierTagSerializer(serializers.Serializer):
    tag = serializers.CharField()


class SupplierCapabilitySerializer(serializers.Serializer):
    capability = serializers.CharField()


class SupplierCategoryLinkSerializer(serializers.Serializer):
    category_ids = serializers.ListField(child=serializers.UUIDField(), allow_empty=False)


class SupplierMetadataSerializer(serializers.Serializer):
    custom_fields = serializers.DictField(required=True)


class SupplierListSerializer(SupplierTimestampedSerializer):
    class Meta:
        model = Supplier
        fields = (
            "id",
            "tenant_id",
            "code",
            "name",
            "legal_name",
            "slug",
            "status",
            "type",
            "risk_level",
            "is_preferred",
            "is_blocked_for_procurement",
            "currency",
            "country",
            "email",
            "phone",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class SupplierDetailSerializer(SupplierSoftDeleteSerializer):
    primary_contact_id = serializers.IntegerField(read_only=True)
    primary_bank_account_id = serializers.IntegerField(read_only=True)
    category_ids = serializers.SerializerMethodField()

    class Meta:
        model = Supplier
        fields = (
            "id",
            "tenant_id",
            "code",
            "name",
            "legal_name",
            "slug",
            "status",
            "type",
            "risk_level",
            "payment_term",
            "email",
            "phone",
            "website",
            "tax_id",
            "vat_number",
            "registration_number",
            "currency",
            "country",
            "language",
            "timezone",
            "description",
            "notes",
            "tags",
            "capabilities",
            "custom_fields",
            "credit_limit",
            "lead_time_days",
            "is_preferred",
            "is_blocked_for_procurement",
            "blocked_reason",
            "activated_at",
            "blocked_at",
            "archived_at",
            "external_id",
            "metadata",
            "primary_contact_id",
            "primary_bank_account_id",
            "category_ids",
            "created_by_id",
            "updated_by_id",
            "created_at",
            "updated_at",
            "is_deleted",
            "deleted_at",
            "deleted_by_id",
        )
        read_only_fields = fields

    def get_primary_contact_id(self, obj):
        contact = obj.primary_contact
        return str(contact.pk) if contact else None

    def get_primary_bank_account_id(self, obj):
        account = obj.primary_bank_account
        return str(account.pk) if account else None

    def get_category_ids(self, obj):
        return [str(c.pk) for c in obj.categories.all()]