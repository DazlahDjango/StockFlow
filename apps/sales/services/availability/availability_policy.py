# apps/sales/services/availability/availability_policy.py

from decimal import Decimal

from apps.sales.constants import SalesConfigKey
from apps.sales.exceptions import PolicyNotAllowed, SalesValidationError

__all__ = ["AvailabilityPolicyService"]


class AvailabilityPolicyService:
    @staticmethod
    def get_policy_value(actor, key, default=None):
        snapshot = getattr(actor, "sales_policy_snapshot", None) or {}
        raw = snapshot.get(key)
        if isinstance(raw, dict):
            raw = raw.get("value")
        return raw if raw is not None else default

    @staticmethod
    def allow_backorder(actor):
        return bool(AvailabilityPolicyService.get_policy_value(actor, SalesConfigKey.ALLOW_BACKORDER, default=False))

    @staticmethod
    def allow_negative_stock(actor):
        return bool(AvailabilityPolicyService.get_policy_value(actor, SalesConfigKey.ALLOW_NEGATIVE_STOCK, default=False))

    @staticmethod
    def allow_partial_fulfilment(actor):
        return bool(AvailabilityPolicyService.get_policy_value(actor, SalesConfigKey.ALLOW_PARTIAL_FULFILMENT, default=True))

    @staticmethod
    def allow_partial_dispatch(actor):
        return bool(AvailabilityPolicyService.get_policy_value(actor, SalesConfigKey.ALLOW_PARTIAL_DISPATCH, default=True))

    @staticmethod
    def require_warehouse(actor):
        return bool(AvailabilityPolicyService.get_policy_value(actor, SalesConfigKey.REQUIRE_WAREHOUSE, default=False))

    @staticmethod
    def low_stock_threshold(actor, default=None):
        value = AvailabilityPolicyService.get_policy_value(actor, SalesConfigKey.LOW_STOCK_WARN, default=default)
        if value is None:
            return None
        try:
            return Decimal(str(value))
        except Exception as exc:
            raise SalesValidationError("Invalid low-stock threshold policy.") from exc

    @staticmethod
    def assert_backorder_allowed(actor):
        if not AvailabilityPolicyService.allow_backorder(actor):
            raise PolicyNotAllowed("Backorders are disabled by tenant policy.")
        return True

    @staticmethod
    def assert_partial_fulfilment_allowed(actor):
        if not AvailabilityPolicyService.allow_partial_fulfilment(actor):
            raise PolicyNotAllowed("Partial fulfilment is disabled by tenant policy.")
        return True

    @staticmethod
    def assert_partial_dispatch_allowed(actor):
        if not AvailabilityPolicyService.allow_partial_dispatch(actor):
            raise PolicyNotAllowed("Partial dispatch is disabled by tenant policy.")
        return True

    @staticmethod
    def assert_warehouse_required(actor):
        if AvailabilityPolicyService.require_warehouse(actor):
            raise PolicyNotAllowed("Warehouse context is required by tenant policy.")
        return True