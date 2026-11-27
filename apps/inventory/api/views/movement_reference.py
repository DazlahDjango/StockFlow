from rest_framework.permissions import IsAuthenticated

from apps.inventory.api.filters import MovementReferenceFilter
from apps.inventory.api.pagination import InventoryPageNumberPagination
from apps.inventory.api.serializers import MovementReferenceSerializer
from apps.inventory.api.views.base import InventoryReadOnlyViewSet
from apps.inventory.models import MovementReference

__all__ = ["MovementReferenceViewSet"]


class MovementReferenceViewSet(InventoryReadOnlyViewSet):
    queryset = MovementReference.objects.all()
    serializer_class = MovementReferenceSerializer
    filterset_class = MovementReferenceFilter
    pagination_class = InventoryPageNumberPagination
    permission_classes = (IsAuthenticated,)
    required_inventory_permissions = frozenset({"inventory.stock_movement.view"})