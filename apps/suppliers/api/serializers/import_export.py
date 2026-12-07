# apps/suppliers/api/serializers/import_export.py

from rest_framework import serializers

from apps.suppliers.constants import SUPPLIER_EXPORT_FIELDS

__all__ = ["SupplierExportRequestSerializer", "SupplierImportRequestSerializer"]


class SupplierExportRequestSerializer(serializers.Serializer):
    format = serializers.ChoiceField(choices=("csv", "json"), default="csv")
    fields = serializers.ListField(child=serializers.CharField(), required=False)
    filters = serializers.DictField(required=False)

    def validate_fields(self, value):
        if not value:
            return list(SUPPLIER_EXPORT_FIELDS)
        unknown = [f for f in value if f not in SUPPLIER_EXPORT_FIELDS]
        if unknown:
            raise serializers.ValidationError(f"Unknown export fields: {', '.join(unknown)}")
        return value


class SupplierImportRequestSerializer(serializers.Serializer):
    format = serializers.ChoiceField(choices=("csv", "json"), default="csv")
    content = serializers.CharField(required=False, allow_blank=True)
    file = serializers.FileField(required=False)

    def validate(self, attrs):
        if not attrs.get("file") and not attrs.get("content"):
            raise serializers.ValidationError("Provide either 'file' or 'content'.")
        return attrs