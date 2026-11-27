from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.inventory.exceptions import InsufficientAvailableStockError, InsufficientStockError, InventoryPermissionDenied, MovementImmutableError, ReasonInactiveError, ReasonMovementTypeMismatchError, ReservationExistsError, TransferSameWarehouseError

__all__ = ["InventoryAssertions"]


class InventoryAssertions:
    @staticmethod
    def assert_tenant(actor, tenant_id):
        AccountAssertions.assert_same_tenant(actor, tenant_id)
        return actor

    @staticmethod
    def assert_policy(actor, policy_code, *, target_user_id=None):
        return AccountAssertions.assert_policy(actor, policy_code, target_user_id=target_user_id)

    @staticmethod
    def assert_warehouse_in_tenant(actor, warehouse):
        if warehouse is None:
            raise InventoryPermissionDenied("Warehouse is required.")
        AccountAssertions.assert_same_tenant(actor, warehouse.tenant_id)
        return actor

    @staticmethod
    def assert_product_in_tenant(actor, product):
        if product is None:
            raise InventoryPermissionDenied("Product is required.")
        AccountAssertions.assert_same_tenant(actor, product.tenant_id)
        return actor

    @staticmethod
    def assert_warehouses_differ(source, destination):
        if source is None or destination is None:
            raise InventoryPermissionDenied("Source and destination warehouses are required.")
        if source.pk == destination.pk:
            raise TransferSameWarehouseError()

    @staticmethod
    def assert_reason_matches_movement(reason, movement_type):
        if reason is None:
            raise InventoryPermissionDenied("Reason is required.")
        if reason.movement_type != movement_type:
            raise ReasonMovementTypeMismatchError(details={"reason_movement_type": reason.movement_type, "movement_type": movement_type})

    @staticmethod
    def assert_reason_active(reason):
        if reason is None or not reason.is_active:
            raise ReasonInactiveError()

    @staticmethod
    def assert_movement_immutable(movement):
        if movement is not None and movement.pk is not None:
            raise MovementImmutableError(details={"movement_id": str(movement.pk)})

    @staticmethod
    def assert_balance_sufficient(balance, quantity):
        if balance is None:
            raise InventoryPermissionDenied("Balance record is required.")
        if quantity is None or quantity <= 0:
            raise InventoryPermissionDenied("Quantity must be positive.")
        if balance.quantity_on_hand < quantity:
            raise InsufficientStockError(details={"on_hand": str(balance.quantity_on_hand), "requested": str(quantity)})
        if (balance.quantity_on_hand - balance.quantity_reserved) < quantity:
            raise InsufficientAvailableStockError(details={"on_hand": str(balance.quantity_on_hand), "reserved": str(balance.quantity_reserved), "requested": str(quantity)})

    @staticmethod
    def assert_reservation_reference_free(existing_reservation):
        if existing_reservation is not None:
            raise ReservationExistsError(details={"reservation_id": str(existing_reservation.pk)})

    @staticmethod
    def assert_reference_pair(reference_type, reference_id):
        if reference_type is None and reference_id:
            raise InventoryPermissionDenied("Reference id provided without reference type.")
        if reference_type is not None and not reference_id:
            raise InventoryPermissionDenied("Reference type provided without reference id.")