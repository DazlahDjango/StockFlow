# apps/sales/api/serializers/sales_note.py

from rest_framework import serializers

from apps.sales.api.serializers.base import ActorContextMixin, TenantScopedSerializerMixin
from apps.sales.constants import SalesNoteType, SalesNoteVisibility
from apps.sales.models import SalesNote

__all__ = [
    "SalesNoteListSerializer",
    "SalesNoteDetailSerializer",
    "SalesNoteCreateSerializer",
    "SalesNoteUpdateSerializer",
]


class SalesNoteListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = SalesNote
        fields = (
            "id",
            "order_id",
            "customer_id",
            "note_type",
            "visibility",
            "title",
            "pinned",
            "created_by_id",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class SalesNoteDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = SalesNote
        fields = (
            "id",
            "tenant_id",
            "order_id",
            "customer_id",
            "note_type",
            "visibility",
            "title",
            "body",
            "pinned",
            "metadata",
            "created_by_id",
            "updated_by_id",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class SalesNoteCreateSerializer(ActorContextMixin, serializers.Serializer):
    order_id = serializers.IntegerField(required=False, allow_null=True)
    customer_id = serializers.IntegerField(required=False, allow_null=True)
    note_type = serializers.ChoiceField(choices=SalesNoteType.choices, required=False, default=SalesNoteType.INTERNAL)
    visibility = serializers.ChoiceField(choices=SalesNoteVisibility.choices, required=False, default=SalesNoteVisibility.TEAM)
    title = serializers.CharField(required=False, allow_blank=True, max_length=255)
    body = serializers.CharField(max_length=2000)
    pinned = serializers.BooleanField(required=False, default=False)
    metadata = serializers.DictField(required=False)

    def validate(self, attrs):
        if not attrs.get("order_id") and not attrs.get("customer_id"):
            raise serializers.ValidationError("A note must reference an order or a customer.")
        return attrs

    def create(self, validated_data):
        from apps.sales.access.assertions import SalesAssertions
        from apps.sales.access.policies import SalesPolicyCode
        from apps.sales.models import Customer, SalesOrder
        from apps.sales.services.sales_audit.sales_audit import SalesAudit
        actor = self.get_actor()
        if actor is None:
            raise serializers.ValidationError("Authenticated actor is required.")
        SalesAssertions.assert_policy(actor, SalesPolicyCode.NOTE_CREATE)
        order = None
        customer = None
        if validated_data.get("order_id"):
            order = SalesOrder.objects.for_tenant(actor.tenant_id).active().filter(pk=validated_data["order_id"]).first()
            if order is None:
                raise serializers.ValidationError({"order_id": "Sales order not found."})
            SalesAssertions.assert_order_in_tenant(actor, order)
        if validated_data.get("customer_id"):
            customer = Customer.objects.for_tenant(actor.tenant_id).active().filter(pk=validated_data["customer_id"]).first()
            if customer is None:
                raise serializers.ValidationError({"customer_id": "Customer not found."})
            SalesAssertions.assert_customer_in_tenant(actor, customer)
        request = self.context.get("request")
        note = SalesNote.objects.create(
            tenant_id=actor.tenant_id,
            order=order,
            customer=customer,
            note_type=validated_data.get("note_type", SalesNoteType.INTERNAL),
            visibility=validated_data.get("visibility", SalesNoteVisibility.TEAM),
            title=validated_data.get("title", ""),
            body=validated_data.get("body"),
            pinned=validated_data.get("pinned", False),
            metadata=validated_data.get("metadata") or {},
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )
        SalesAudit.record_note(note=note, actor=actor.user_id, event_code="sales.note_created", request=request)
        return note


class SalesNoteUpdateSerializer(ActorContextMixin, serializers.Serializer):
    note_type = serializers.ChoiceField(choices=SalesNoteType.choices, required=False)
    visibility = serializers.ChoiceField(choices=SalesNoteVisibility.choices, required=False)
    title = serializers.CharField(required=False, allow_blank=True, max_length=255)
    body = serializers.CharField(required=False, max_length=2000)
    pinned = serializers.BooleanField(required=False)
    metadata = serializers.DictField(required=False)

    def update(self, instance, validated_data):
        from apps.sales.access.assertions import SalesAssertions
        from apps.sales.access.policies import SalesPolicyCode
        from apps.sales.services.sales_audit.sales_audit import SalesAudit
        actor = self.get_actor()
        if actor is None:
            raise serializers.ValidationError("Authenticated actor is required.")
        SalesAssertions.assert_policy(actor, SalesPolicyCode.NOTE_EDIT)
        SalesAssertions.assert_note_in_tenant(actor, instance)
        if not getattr(actor, "is_tenant_admin", False) and str(instance.created_by_id) != str(actor.user_id):
            raise serializers.ValidationError("Only the author or an administrator can edit this note.")
        request = self.context.get("request")
        before = {field.name: getattr(instance, field.name) for field in instance._meta.concrete_fields}
        for field in ("note_type", "visibility", "title", "body", "pinned", "metadata"):
            if field in validated_data:
                setattr(instance, field, validated_data[field])
        instance.updated_by_id = getattr(actor, "user_id", None)
        instance.save()
        SalesAudit.record_note(note=instance, actor=getattr(actor, "user_id", None), event_code="sales.note_updated", before=before, request=request)
        return instance