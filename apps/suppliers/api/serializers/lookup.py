# apps/suppliers/api/serializers/lookup.py

from rest_framework import serializers

from apps.suppliers.models import Supplier

__all__ = ["SupplierLookupSerializer"]


class SupplierLookupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ("id", "code", "name", "status", "type")
        read_only_fields = fields