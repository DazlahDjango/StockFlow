from rest_framework import serializers

from apps.tenants.constants import DOMAIN_HOSTNAME_MAX_LENGTH
from apps.tenants.models import TenantDomain
from apps.tenants.validators import validate_hostname


class DomainReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = TenantDomain
        fields = ("id", "hostname", "status", "is_primary", "verified_at", "failed_at", "created_at")
        read_only_fields = fields


class DomainCreateSerializer(serializers.Serializer):
    hostname = serializers.CharField(max_length=DOMAIN_HOSTNAME_MAX_LENGTH, validators=[validate_hostname])
    is_primary = serializers.BooleanField(required=False, default=False)

    def validate_hostname(self, value):
        return value.strip().lower().rstrip(".")


class DomainVerifySerializer(serializers.Serializer):
    token = serializers.CharField(min_length=8, max_length=128, trim_whitespace=True)