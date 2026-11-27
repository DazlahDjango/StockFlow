from apps.inventory.api.permissions.base import InventoryBasePermission
from apps.inventory.validators import validate_idempotency_key
from apps.inventory.exceptions import IdempotencyConflictError

__all__ = ["RequiresIdempotencyKey", "IdempotencyKeyHeaderMixin"]


IDEMPOTENCY_HEADER = "HTTP_IDEMPOTENCY_KEY"


class RequiresIdempotencyKey(InventoryBasePermission):
    code = "idempotency_key_required"
    message = "Idempotency-Key header is required."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        if not getattr(view, "requires_idempotency_key", True):
            return True
        raw = request.META.get(IDEMPOTENCY_HEADER) or request.headers.get("Idempotency-Key")
        if not raw:
            return self.deny()
        try:
            validate_idempotency_key(raw)
        except IdempotencyConflictError:
            return self.deny(code="idempotency_key_invalid", message="Idempotency-Key header is invalid.")
        except Exception:
            return self.deny(code="idempotency_key_invalid", message="Idempotency-Key header is invalid.")
        return True


class IdempotencyKeyHeaderMixin:
    requires_idempotency_key = True

    def get_idempotency_key(self, request):
        return request.META.get(IDEMPOTENCY_HEADER) or request.headers.get("Idempotency-Key") or ""