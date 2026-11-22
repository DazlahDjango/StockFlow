# api/serializers/context_serializers.py
from rest_framework import serializers


class ContextTenantSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    slug = serializers.CharField(read_only=True)
    name = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)


class ContextMembershipSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    role = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)


class ContextReadSerializer(serializers.Serializer):
    tenant = ContextTenantSerializer(read_only=True)
    membership = ContextMembershipSerializer(read_only=True)
    permissions = serializers.ListField(child=serializers.CharField(), read_only=True)