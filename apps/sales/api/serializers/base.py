# apps/sales/api/serializers/base.py

from rest_framework import serializers

__all__ = ["TenantScopedSerializerMixin", "ActorContextMixin"]


class TenantScopedSerializerMixin:
    def get_tenant_id(self):
        request = self.context.get("request")
        if request is None:
            return None
        actor = getattr(request, "sales_actor", None)
        if actor is not None and getattr(actor, "tenant_id", None):
            return actor.tenant_id
        tenant = getattr(request, "tenant", None)
        return getattr(tenant, "pk", None)

    def validate_tenant_scope(self, value):
        tenant_id = self.get_tenant_id()
        value_tenant = getattr(value, "tenant_id", None)
        if tenant_id is None or value_tenant is None:
            return value
        if str(value_tenant) != str(tenant_id):
            raise serializers.ValidationError("Record does not belong to the resolved tenant.")
        return value


class ActorContextMixin:
    def get_actor(self):
        request = self.context.get("request")
        if request is None:
            return None
        return getattr(request, "sales_actor", None)

    def get_actor_user_id(self):
        actor = self.get_actor()
        if actor is None:
            return None
        return getattr(actor, "user_id", None)