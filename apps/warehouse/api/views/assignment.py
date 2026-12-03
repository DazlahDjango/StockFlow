from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.accounts.models import User
from apps.warehouse.api.filters import AssignmentFilter
from apps.warehouse.api.pagination import WarehousePagination
from apps.warehouse.api.permissions import CanAssignUsers, CanRevokeAssignment, CanSetPrimaryAssignment, CanViewAssignments
from apps.warehouse.api.permissions.base import WarehouseIsAuthenticated, WarehouseScopedPermission
from apps.warehouse.api.serializers import AssignmentActionSerializer, AssignmentBulkAssignSerializer, AssignmentCreateSerializer, AssignmentListSerializer, AssignmentRevokeSerializer, AssignmentSerializer, AssignmentUpdateRoleSerializer
from apps.warehouse.api.views.mixins import TenantSlugMixin
from apps.warehouse.services.assignment import AssignmentLifecycleService, AssignmentQueryService
from apps.warehouse.services.warehouse import WarehouseQueryService


class AssignmentViewSet(TenantSlugMixin, ViewSet):
    pagination_class = WarehousePagination
    filter_class = AssignmentFilter
    permission_classes = [WarehouseIsAuthenticated]

    def get_permissions(self):
        action_map = {
            "list": [CanViewAssignments],
            "retrieve": [CanViewAssignments],
            "create": [CanAssignUsers],
            "bulk_assign": [CanAssignUsers],
            "update_role": [CanAssignUsers],
            "set_primary": [CanSetPrimaryAssignment],
            "suspend": [CanRevokeAssignment],
            "resume": [CanAssignUsers],
            "revoke": [CanRevokeAssignment],
            "destroy": [CanRevokeAssignment],
        }
        classes = [WarehouseIsAuthenticated(), WarehouseScopedPermission()] + [cls() for cls in action_map.get(self.action, [CanViewAssignments])]
        return classes

    def _paginate(self, request, queryset, serializer_class):
        filter_backend = self.filter_class(data=request.query_params, queryset=queryset)
        queryset = filter_backend.qs
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = serializer_class(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def _resolve_warehouse(self, request, warehouse_id):
        actor = self.get_actor(request)
        return WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=warehouse_id)

    def list(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        qs = AssignmentQueryService.list_for_warehouse(actor, warehouse=warehouse)
        return self._paginate(request, qs, AssignmentListSerializer)

    def retrieve(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        assignment = AssignmentQueryService.get(actor, tenant=request.tenant, assignment_id=pk)
        return Response(AssignmentSerializer(assignment).data)

    def create(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        serializer = AssignmentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = self._resolve_user(serializer.validated_data["user"])
        assignment = AssignmentLifecycleService.assign(
            actor,
            warehouse=warehouse,
            user=user,
            role=serializer.validated_data["role"],
            is_primary=serializer.validated_data["is_primary"],
            notes=serializer.validated_data["notes"],
            request=request,
        )
        return Response(AssignmentSerializer(assignment).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"], url_path="bulk-assign")
    def bulk_assign(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        serializer = AssignmentBulkAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        created = []
        for user_id in serializer.validated_data["users"]:
            user = self._resolve_user(user_id)
            assignment = AssignmentLifecycleService.assign(actor, warehouse=warehouse, user=user, role=serializer.validated_data["role"], is_primary=False, notes=serializer.validated_data["notes"], request=request)
            created.append(AssignmentSerializer(assignment).data)
        return Response({"created": created, "count": len(created)}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="update-role")
    def update_role(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        assignment = AssignmentQueryService.get(actor, tenant=request.tenant, assignment_id=pk)
        serializer = AssignmentUpdateRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assignment = AssignmentLifecycleService.update_role(actor, assignment=assignment, role=serializer.validated_data["role"], request=request)
        return Response(AssignmentSerializer(assignment).data)

    @action(detail=True, methods=["post"], url_path="set-primary")
    def set_primary(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        assignment = AssignmentQueryService.get(actor, tenant=request.tenant, assignment_id=pk)
        assignment = AssignmentLifecycleService.set_primary(actor, assignment=assignment, request=request)
        return Response(AssignmentSerializer(assignment).data)

    @action(detail=True, methods=["post"], url_path="suspend")
    def suspend(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        assignment = AssignmentQueryService.get(actor, tenant=request.tenant, assignment_id=pk)
        serializer = AssignmentActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assignment = AssignmentLifecycleService.suspend(actor, assignment=assignment, reason=serializer.validated_data["reason"], request=request)
        return Response(AssignmentSerializer(assignment).data)

    @action(detail=True, methods=["post"], url_path="resume")
    def resume(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        assignment = AssignmentQueryService.get(actor, tenant=request.tenant, assignment_id=pk)
        assignment = AssignmentLifecycleService.resume(actor, assignment=assignment, request=request)
        return Response(AssignmentSerializer(assignment).data)

    @action(detail=True, methods=["post"], url_path="revoke")
    def revoke(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        assignment = AssignmentQueryService.get(actor, tenant=request.tenant, assignment_id=pk)
        serializer = AssignmentRevokeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assignment = AssignmentLifecycleService.revoke(actor, assignment=assignment, reason=serializer.validated_data["reason"], request=request)
        return Response(AssignmentSerializer(assignment).data)

    def destroy(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        assignment = AssignmentQueryService.get(actor, tenant=request.tenant, assignment_id=pk)
        AssignmentLifecycleService.soft_delete(actor, assignment=assignment, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def _resolve_user(self, user_id):
        from apps.accounts.models import User
        from apps.tenants.models import TenantMembership
        from apps.common.exceptions import ResourceNotFound
        active_membership = TenantMembership.objects.filter(
            tenant=self.request.tenant,
            user_id=user_id,
            is_deleted=False,
        ).only("user_id").first()
        if active_membership is None:
            raise ResourceNotFound("User is not a member of this tenant.", details={"user_id": str(user_id)})
        user = User.objects.filter(pk=user_id, is_active=True).first()
        if user is None:
            raise ResourceNotFound("User not found.", details={"user_id": str(user_id)})
        return user

    def get_actor(self, request):
        from apps.warehouse.access.actor import require_warehouse_actor
        return require_warehouse_actor(request)