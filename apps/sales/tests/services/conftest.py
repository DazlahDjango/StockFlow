# apps/sales/tests/services/conftest.py

import pytest


@pytest.fixture
def inventory_bridge():
    from apps.inventory import constants as inv

    class Bridge:
        ReferenceType = inv.ReferenceType
        MovementType = inv.MovementType

        @staticmethod
        def reference(*names, default=None):
            for name in names:
                if hasattr(inv.ReferenceType, name):
                    return getattr(inv.ReferenceType, name)
            if default is not None:
                return default
            raise AttributeError(
                f"Inventory ReferenceType does not define any of {names}. "
                f"Available: {[n for n in dir(inv.ReferenceType) if n.isupper()]}"
            )

        @staticmethod
        def movement(name):
            if not hasattr(inv.MovementType, name):
                raise AttributeError(
                    f"Inventory MovementType does not define {name}. "
                    f"Available: {[n for n in dir(inv.MovementType) if n.isupper()]}"
                )
            return getattr(inv.MovementType, name)

    return Bridge


@pytest.fixture
def stub_inventory_services(monkeypatch):
    """Records every inventory-side call sales makes so tests can assert on it."""

    class Recorder:
        def __init__(self):
            self.calls = []

        def make_stub(self, module_path, attr):
            def _stub(*args, **kwargs):
                self.calls.append({"target": f"{module_path}.{attr}", "args": args, "kwargs": kwargs})
                class _Result:
                    movement = None
                    pk = "stub-movement-pk"
                if module_path == "ReservationService" and attr == "create_reservation":
                    from apps.inventory.tests.factories import StockReservationFactory

                    return StockReservationFactory(
                        tenant=kwargs["tenant"],
                        product=kwargs["product"],
                        warehouse=kwargs["warehouse"],
                        quantity=kwargs["quantity"],
                        reference_type=kwargs["reference_type"],
                        reference_id=kwargs["reference_id"],
                        expires_at=kwargs["expires_at"],
                    )
                if module_path in {"IssueService", "ReceiptService"} and attr == "post":
                    from apps.inventory.constants import MovementDirection
                    from apps.inventory.tests.factories import StockMovementFactory

                    request = args[-1]
                    _Result.movement = StockMovementFactory(
                        tenant=request.tenant,
                        product=request.product,
                        warehouse=request.warehouse,
                        movement_type=request.movement_type,
                        direction=(
                            MovementDirection.OUT
                            if request.movement_type == "issue"
                            else MovementDirection.IN
                        ),
                        reference_type=request.reference_type,
                        reference_id=request.reference_id,
                        quantity=request.quantity,
                        idempotency_key=request.idempotency_key,
                    )
                    _Result.pk = _Result.movement.pk
                return _Result()
            return _stub

        def filter(self, target):
            return [c for c in self.calls if c["target"].endswith(target)]

    recorder = Recorder()

    try:
        from apps.inventory.services.availability import reservation as reservation_module
    except ImportError:
        reservation_module = None

    try:
        from apps.inventory.services.posting import ledger as ledger_module
    except ImportError:
        ledger_module = None

    if reservation_module is not None:
        monkeypatch.setattr(reservation_module.ReservationService, "create_reservation", classmethod(recorder.make_stub("ReservationService", "create_reservation")))
        monkeypatch.setattr(reservation_module.ReservationService, "release_reservation", classmethod(recorder.make_stub("ReservationService", "release_reservation")))
        monkeypatch.setattr(reservation_module.ReservationService, "expire_reservation", classmethod(recorder.make_stub("ReservationService", "expire_reservation")))

    try:
        from apps.inventory.services.posting import receipt as receipt_module
        monkeypatch.setattr(receipt_module.ReceiptService, "post", classmethod(recorder.make_stub("ReceiptService", "post")))
    except ImportError:
        pass

    try:
        from apps.inventory.services.posting import issue as issue_module
        monkeypatch.setattr(issue_module.IssueService, "post", classmethod(recorder.make_stub("IssueService", "post")))
    except ImportError:
        pass

    try:
        from apps.inventory.services.posting import reversal as reversal_module
        monkeypatch.setattr(reversal_module.ReversalService, "reverse_movement", classmethod(recorder.make_stub("ReversalService", "reverse_movement")))
    except ImportError:
        pass

    return recorder