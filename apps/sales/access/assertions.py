# apps/sales/access/assertions.py

from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.accounts.exceptions import PermissionDeniedError
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.exceptions import SalesPermissionDenied

__all__ = ["SalesAssertions"]


class SalesAssertions:
    @staticmethod
    def _assert_same_tenant(actor, tenant_id):
        try:
            AccountAssertions.assert_same_tenant(actor, tenant_id)
        except PermissionDeniedError as exc:
            raise SalesPermissionDenied(str(exc)) from exc

    @staticmethod
    def assert_tenant(actor, tenant_id):
        SalesAssertions._assert_same_tenant(actor, tenant_id)
        return actor

    @staticmethod
    def assert_policy(actor, policy_code, *, target_user_id=None):
        return AccountAssertions.assert_policy(actor, policy_code, target_user_id=target_user_id)

    @staticmethod
    def assert_order_in_tenant(actor, order):
        if order is None:
            raise SalesPermissionDenied("Sales order is required.")
        SalesAssertions._assert_same_tenant(actor, order.tenant_id)
        return actor

    @staticmethod
    def assert_order_line_in_tenant(actor, line):
        if line is None:
            raise SalesPermissionDenied("Sales order line is required.")
        SalesAssertions._assert_same_tenant(actor, line.tenant_id)
        return actor

    @staticmethod
    def assert_order_line_matches_order(line, order):
        if line is None or order is None:
            raise SalesPermissionDenied("Sales order and line are required.")
        if line.order_id != order.pk:
            raise SalesPermissionDenied("Sales order line does not belong to the target order.")

    @staticmethod
    def assert_reservation_in_tenant(actor, reservation):
        if reservation is None:
            raise SalesPermissionDenied("Reservation is required.")
        SalesAssertions._assert_same_tenant(actor, reservation.tenant_id)
        return actor

    @staticmethod
    def assert_fulfilment_in_tenant(actor, fulfilment):
        if fulfilment is None:
            raise SalesPermissionDenied("Fulfilment is required.")
        SalesAssertions._assert_same_tenant(actor, fulfilment.tenant_id)
        return actor

    @staticmethod
    def assert_dispatch_in_tenant(actor, dispatch):
        if dispatch is None:
            raise SalesPermissionDenied("Dispatch is required.")
        SalesAssertions._assert_same_tenant(actor, dispatch.tenant_id)
        return actor

    @staticmethod
    def assert_cancellation_in_tenant(actor, cancellation):
        if cancellation is None:
            raise SalesPermissionDenied("Cancellation is required.")
        SalesAssertions._assert_same_tenant(actor, cancellation.tenant_id)
        return actor

    @staticmethod
    def assert_return_in_tenant(actor, return_order):
        if return_order is None:
            raise SalesPermissionDenied("Return is required.")
        SalesAssertions._assert_same_tenant(actor, return_order.tenant_id)
        return actor

    @staticmethod
    def assert_return_line_in_tenant(actor, return_line):
        if return_line is None:
            raise SalesPermissionDenied("Return line is required.")
        SalesAssertions._assert_same_tenant(actor, return_line.tenant_id)
        return actor

    @staticmethod
    def assert_customer_in_tenant(actor, customer):
        if customer is None:
            raise SalesPermissionDenied("Customer is required.")
        SalesAssertions._assert_same_tenant(actor, customer.tenant_id)
        return actor

    @staticmethod
    def assert_contact_in_tenant(actor, contact):
        if contact is None:
            raise SalesPermissionDenied("Customer contact is required.")
        SalesAssertions._assert_same_tenant(actor, contact.tenant_id)
        return actor

    @staticmethod
    def assert_contact_matches_customer(contact, customer):
        if contact is None or customer is None:
            raise SalesPermissionDenied("Contact and customer are required.")
        if contact.customer_id != customer.pk:
            raise SalesPermissionDenied("Contact does not belong to the target customer.")

    @staticmethod
    def assert_note_in_tenant(actor, note):
        if note is None:
            raise SalesPermissionDenied("Sales note is required.")
        SalesAssertions._assert_same_tenant(actor, note.tenant_id)
        return actor

    @staticmethod
    def assert_policy_record_in_tenant(actor, policy):
        if policy is None:
            raise SalesPermissionDenied("Sales policy is required.")
        SalesAssertions._assert_same_tenant(actor, policy.tenant_id)
        return actor

    @staticmethod
    def assert_warehouse_in_tenant(actor, warehouse):
        if warehouse is None:
            raise SalesPermissionDenied("Warehouse is required.")
        SalesAssertions._assert_same_tenant(actor, warehouse.tenant_id)
        return actor

    @staticmethod
    def assert_warehouse_scope(actor, warehouse):
        if warehouse is None:
            raise SalesPermissionDenied("Warehouse is required.")
        assigned_ids = getattr(actor, "warehouse_ids", None)
        if not assigned_ids:
            return actor
        if warehouse.pk not in assigned_ids:
            raise SalesPermissionDenied("Actor is not assigned to the target warehouse.")
        return actor

    @staticmethod
    def assert_order_mutable(order):
        if order is None:
            raise SalesPermissionDenied("Sales order is required.")
        from apps.sales.constants import SalesOrderStatus
        if order.status in {SalesOrderStatus.CANCELLED, SalesOrderStatus.COMPLETED, SalesOrderStatus.RETURNED, SalesOrderStatus.EXPIRED}:
            raise SalesPermissionDenied("Sales order is not mutable in its current status.")

    @staticmethod
    def assert_order_cancellable(order):
        if order is None:
            raise SalesPermissionDenied("Sales order is required.")
        from apps.sales.constants import SalesOrderStatus
        if order.status in {SalesOrderStatus.CANCELLED, SalesOrderStatus.COMPLETED, SalesOrderStatus.RETURNED}:
            raise SalesPermissionDenied("Sales order cannot be cancelled in its current status.")

    @staticmethod
    def assert_reservation_releasable(reservation):
        if reservation is None:
            raise SalesPermissionDenied("Reservation is required.")
        from apps.sales.constants import ReservationStatus
        if reservation.status in {ReservationStatus.CONSUMED, ReservationStatus.RELEASED, ReservationStatus.EXPIRED, ReservationStatus.CANCELLED}:
            raise SalesPermissionDenied("Reservation is already terminal.")

    @staticmethod
    def assert_fulfilment_mutable(fulfilment):
        if fulfilment is None:
            raise SalesPermissionDenied("Fulfilment is required.")
        from apps.sales.constants import FulfilmentStatus
        if fulfilment.status in {FulfilmentStatus.DISPATCHED, FulfilmentStatus.CANCELLED, FulfilmentStatus.FAILED}:
            raise SalesPermissionDenied("Fulfilment is not mutable in its current status.")

    @staticmethod
    def assert_dispatch_mutable(dispatch):
        if dispatch is None:
            raise SalesPermissionDenied("Dispatch is required.")
        from apps.sales.constants import DispatchStatus
        if dispatch.status in {DispatchStatus.DELIVERED, DispatchStatus.CANCELLED, DispatchStatus.RETURNED}:
            raise SalesPermissionDenied("Dispatch is not mutable in its current status.")

    @staticmethod
    def assert_return_mutable(return_order):
        if return_order is None:
            raise SalesPermissionDenied("Return is required.")
        from apps.sales.constants import ReturnStatus
        if return_order.status in {ReturnStatus.COMPLETED, ReturnStatus.CANCELLED, ReturnStatus.REJECTED, ReturnStatus.WRITTEN_OFF}:
            raise SalesPermissionDenied("Return is not mutable in its current status.")

    @staticmethod
    def assert_return_approvable(return_order):
        if return_order is None:
            raise SalesPermissionDenied("Return is required.")
        from apps.sales.constants import ReturnStatus
        if return_order.status not in {ReturnStatus.REQUESTED, ReturnStatus.PENDING_APPROVAL}:
            raise SalesPermissionDenied("Return is not awaiting approval.")

    @staticmethod
    def assert_return_requestable(order_status):
        from apps.sales.constants import SalesOrderStatus
        if order_status not in {SalesOrderStatus.PARTIALLY_DISPATCHED, SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED, SalesOrderStatus.RETURNED, SalesOrderStatus.PARTIALLY_RETURNED}:
            raise SalesPermissionDenied("Sales order is not eligible for a return.")

    @staticmethod
    def assert_customer_active(customer):
        if customer is None:
            raise SalesPermissionDenied("Customer is required.")
        from apps.sales.constants import CustomerStatus
        if customer.status == CustomerStatus.BLACKLISTED:
            raise SalesPermissionDenied("Customer is blacklisted.")
        if customer.status != CustomerStatus.ACTIVE:
            raise SalesPermissionDenied("Customer is not active.")

    @staticmethod
    def assert_price_override_allowed(actor):
        if not getattr(actor, "can_override_price", False):
            raise SalesPermissionDenied("Actor cannot override prices.")
        return actor

    @staticmethod
    def assert_discount_override_allowed(actor, requested_percent):
        if not getattr(actor, "can_override_discount", False):
            raise SalesPermissionDenied("Actor cannot override discounts.")
        limit = getattr(actor, "max_discount_percent", 0.0)
        if requested_percent is not None and float(requested_percent) > float(limit):
            raise SalesPermissionDenied("Discount exceeds the actor's allowed maximum.")
        return actor

    @staticmethod
    def assert_actor_matches_requester(actor, requester_id):
        if not actor or not actor.user_id:
            raise SalesPermissionDenied("Authenticated actor is required.")
        if requester_id is not None and str(requester_id) != str(actor.user_id) and not getattr(actor, "is_tenant_admin", False):
            raise SalesPermissionDenied("Actor is not allowed to act on behalf of the requester.")
        return actor

    @staticmethod
    def assert_idempotency_replay(existing_record, incoming_key):
        if existing_record is None or not incoming_key:
            return
        if existing_record.idempotency_key and existing_record.idempotency_key != incoming_key:
            raise SalesPermissionDenied("Idempotency key mismatch for the existing record.")

    @staticmethod
    def assert_quantity_within_remaining(requested, remaining):
        if requested is None or remaining is None:
            raise SalesPermissionDenied("Quantities are required.")
        if requested <= 0:
            raise SalesPermissionDenied("Requested quantity must be positive.")
        if requested > remaining:
            raise SalesPermissionDenied("Requested quantity exceeds the remaining amount.")

    @staticmethod
    def assert_return_within_window(dispatch, window_days):
        if dispatch is None:
            raise SalesPermissionDenied("Dispatch is required for return eligibility.")
        if dispatch.dispatched_at is None:
            raise SalesPermissionDenied("Dispatch has not been shipped yet.")
        from django.utils import timezone
        elapsed = timezone.now() - dispatch.dispatched_at
        if int(window_days) >= 0 and elapsed.days > int(window_days):
            raise SalesPermissionDenied("Return window has expired.")

    @staticmethod
    def assert_policy_flag(actor, key, expected=True):
        snapshot = getattr(actor, "sales_policy_snapshot", None) or {}
        value = snapshot.get(key)
        if isinstance(value, dict):
            value = value.get("value")
        actual = bool(value) if isinstance(value, bool) else bool(expected)
        if actual != expected:
            raise SalesPermissionDenied(f"Sales policy '{key}' does not permit this action.")
        return actor

    @staticmethod
    def assert_order_requires_approval(order, threshold):
        if order is None:
            raise SalesPermissionDenied("Sales order is required.")
        if threshold is None:
            return False
        return float(order.total_amount or 0) >= float(threshold)

    @staticmethod
    def assert_cancellation_reason_provided(reason_details):
        if not reason_details:
            raise SalesPermissionDenied("A cancellation reason must be provided.")

    @staticmethod
    def assert_return_reason_provided(reason, reason_details):
        from apps.sales.constants import ReturnReason
        if reason == ReturnReason.OTHER and not reason_details:
            raise SalesPermissionDenied("Detailed reason is required for 'other'.")