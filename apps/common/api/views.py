from django.db import models
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.models.audit import AuditEvent
from apps.common.api.serializers import AuditEventSerializer
from apps.common.api.filters import AuditEventFilter
from apps.accounts.api.pagination import StandardPagination
from apps.accounts.exceptions import PermissionDeniedError, TenantContextMissingError


class HealthView(APIView):
    """Simple liveness probe for load balancers."""
    permission_classes = []
    
    def get(self, request):
        return Response({"status": "ok", "service": "stockflow-common"})


class AuditEventViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Strictly read-only. Enforces tenant isolation at the queryset level.
    """
    serializer_class = AuditEventSerializer
    filterset_class = AuditEventFilter
    pagination_class = StandardPagination

    def get_queryset(self):
        actor = getattr(self.request, "actor", None)
        tenant = getattr(self.request, "tenant", None)

        if actor is None:
            return AuditEvent.objects.none()

        # Platform admins see ALL audit events across all tenants
        if actor.is_platform_admin or actor.is_superuser:
            return AuditEvent.objects.all()

        # Tenant admins only see their own tenant's events
        if tenant is not None and actor.is_tenant_admin:
            return AuditEvent.objects.filter(tenant=tenant)

        # Regular users get nothing (audit logs are admin-only)
        return AuditEvent.objects.none()