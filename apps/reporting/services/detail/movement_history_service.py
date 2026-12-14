# apps/reporting/services/detail/movement_history_service.py
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.data import inventory as inventory_data

__all__ = ["build", "summary"]


def build(scope, *, product_id=None, warehouse_id=None, movement_type=None, direction=None, reference_type=None, reason_id=None, days=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.movement.view")
    qs = inventory_data.get_movements(
        scope,
        product_id=product_id,
        warehouse_id=warehouse_id,
        movement_type=movement_type,
        direction=direction,
        reference_type=reference_type,
        reason_id=reason_id,
        days=days,
    )
    return qs


def summary(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_report_access(current_actor(), scope, "reporting.movement.view")
    return {
        "movements": inventory_data.get_movements_summary(scope, days=days),
        "by_type": inventory_data.get_movements_by_type(scope, days=days),
        "by_direction": inventory_data.get_movements_by_direction(scope, days=days),
        "by_reference_type": inventory_data.get_movements_by_reference_type(scope, days=days),
        "by_reason": inventory_data.get_movements_by_reason(scope, days=days),
        "volume_by_day": inventory_data.get_movement_volume_by_day(scope, days=days),
        "volume_by_warehouse": inventory_data.get_movement_volume_by_warehouse(scope, days=days),
    }