# apps/sales/api/serializers/customer_contact.py

from rest_framework import serializers

from apps.sales.api.serializers.base import ActorContextMixin, TenantScopedSerializerMixin
from apps.sales.constants import ContactType
from apps.sales.models import CustomerContact

__all__ = [
    "CustomerContactListSerializer",
    "CustomerContactDetailSerializer",
    "CustomerContactCreateSerializer",
    "CustomerContactUpdateSerializer",
]


class CustomerContactListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = CustomerContact
        fields = (
            "id",
            "customer_id",
            "contact_type",
            "first_name",
            "last_name",
            "company",
            "job_title",
            "email",
            "phone",
            "mobile",
            "is_primary",
            "is_active",
            "receives_notifications",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class CustomerContactDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = CustomerContact
        fields = (
            "id",
            "tenant_id",
            "customer_id",
            "contact_type",
            "first_name",
            "last_name",
            "company",
            "job_title",
            "email",
            "phone",
            "mobile",
            "fax",
            "notes",
            "is_active",
            "is_primary",
            "receives_notifications",
            "metadata",
            "created_at",
            "updated_at",
            "created_by_id",
            "updated_by_id",
        )
        read_only_fields = fields


class CustomerContactCreateSerializer(ActorContextMixin, serializers.Serializer):
    customer_id = serializers.IntegerField()
    contact_type = serializers.ChoiceField(choices=ContactType.choices, required=False, default=ContactType.GENERAL)
    first_name = serializers.CharField(max_length=128)
    last_name = serializers.CharField(required=False, allow_blank=True, max_length=128)
    company = serializers.CharField(required=False, allow_blank=True, max_length=255)
    job_title = serializers.CharField(required=False, allow_blank=True, max_length=128)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True, max_length=32)
    mobile = serializers.CharField(required=False, allow_blank=True, max_length=32)
    fax = serializers.CharField(required=False, allow_blank=True, max_length=32)
    is_primary = serializers.BooleanField(required=False, default=False)
    receives_notifications = serializers.BooleanField(required=False, default=True)
    notes = serializers.CharField(required=False, allow_blank=True)
    metadata = serializers.DictField(required=False)

    def create(self, validated_data):
        from apps.sales.services.customer.customer_contact import CustomerContactService
        actor = self.get_actor()
        if actor is None:
            raise serializers.ValidationError("Authenticated actor is required.")
        request = self.context.get("request")
        return CustomerContactService.create_contact(
            actor=actor,
            customer_id=validated_data.get("customer_id"),
            first_name=validated_data.get("first_name"),
            request=request,
            last_name=validated_data.get("last_name", ""),
            company=validated_data.get("company", ""),
            job_title=validated_data.get("job_title", ""),
            email=validated_data.get("email", ""),
            phone=validated_data.get("phone", ""),
            mobile=validated_data.get("mobile", ""),
            fax=validated_data.get("fax", ""),
            contact_type=validated_data.get("contact_type", ContactType.GENERAL),
            is_primary=validated_data.get("is_primary", False),
            receives_notifications=validated_data.get("receives_notifications", True),
            notes=validated_data.get("notes", ""),
            metadata=validated_data.get("metadata"),
        )


class CustomerContactUpdateSerializer(ActorContextMixin, serializers.Serializer):
    contact_type = serializers.ChoiceField(choices=ContactType.choices, required=False)
    first_name = serializers.CharField(required=False, max_length=128)
    last_name = serializers.CharField(required=False, allow_blank=True, max_length=128)
    company = serializers.CharField(required=False, allow_blank=True, max_length=255)
    job_title = serializers.CharField(required=False, allow_blank=True, max_length=128)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True, max_length=32)
    mobile = serializers.CharField(required=False, allow_blank=True, max_length=32)
    fax = serializers.CharField(required=False, allow_blank=True, max_length=32)
    is_primary = serializers.BooleanField(required=False)
    is_active = serializers.BooleanField(required=False)
    receives_notifications = serializers.BooleanField(required=False)
    notes = serializers.CharField(required=False, allow_blank=True)
    metadata = serializers.DictField(required=False)

    def update(self, instance, validated_data):
        from apps.sales.services.customer.customer_contact import CustomerContactService
        actor = self.get_actor()
        if actor is None:
            raise serializers.ValidationError("Authenticated actor is required.")
        request = self.context.get("request")
        return CustomerContactService.update_contact(actor=actor, contact=instance, request=request, **validated_data)