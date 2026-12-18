from __future__ import annotations

from typing import Any

from rest_framework import serializers


class ConfigsModelSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = None
        fields = "__all__"
        read_only_fields = ("id", "created_at", "updated_at")


class ConfigsReadSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = None
        fields = "__all__"
        read_only_fields = fields


class SoftDeleteSerializer(ConfigsModelSerializer):
    is_deleted = serializers.BooleanField(read_only=True)
    deleted_at = serializers.DateTimeField(read_only=True)


class UUIDSerializer(serializers.Serializer):
    uuid = serializers.CharField(max_length=64)


class ActionResponseSerializer(serializers.Serializer):
    status = serializers.CharField()
    message = serializers.CharField(allow_blank=True)


class ErrorEnvelopeSerializer(serializers.Serializer):
    error = serializers.DictField()