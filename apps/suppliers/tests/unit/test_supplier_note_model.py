# apps/suppliers/tests/unit/test_supplier_note_model.py

from apps.suppliers.constants import SupplierNoteVisibility

__all__ = [
    "test_note_defaults",
]


def test_note_defaults(supplier_note):
    assert supplier_note.visibility == SupplierNoteVisibility.INTERNAL
    assert supplier_note.is_pinned is False