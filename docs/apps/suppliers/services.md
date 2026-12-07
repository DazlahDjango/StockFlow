context.py, helpers.py, permissions.py, filters.py, pagination.py

lifecycle/ (transition engine) + audit/ (already delivered, wired)

supplier/ (create, update, query, lookup, validate, then status/block/archive/restore/delete/soft_delete/preferred/capability/tag/metadata/category_link/bulk_update)

contact/, address/

document/ (including storage.py)

category/, bank_account/, note/

setting/, quota/

import_export/

references/ (procurement/inventory/reporting read-only interfaces)

apps/suppliers/services/
├── __init__.py
│
├── context.py
├── helpers.py
├── filters.py
├── permissions.py
├── pagination.py
│
├── supplier/
│   ├── __init__.py
│   ├── create.py
│   ├── update.py
│   ├── bulk_update.py
│   ├── status.py
│   ├── block.py
│   ├── archive.py
│   ├── restore.py
│   ├── delete.py
│   ├── soft_delete.py
│   ├── preferred.py
│   ├── capability.py
│   ├── tag.py
│   ├── metadata.py
│   ├── category_link.py
│   ├── query.py
│   ├── lookup.py
│   └── validate.py
│
├── contact/
│   ├── __init__.py
│   ├── create.py
│   ├── update.py
│   ├── delete.py
│   ├── restore.py
│   ├── primary.py
│   ├── notify.py
│   ├── query.py
│   └── validate.py
│
├── address/
│   ├── __init__.py
│   ├── create.py
│   ├── update.py
│   ├── delete.py
│   ├── restore.py
│   ├── default.py
│   ├── query.py
│   └── validate.py
│
├── document/
│   ├── __init__.py
│   ├── upload.py
│   ├── replace.py
│   ├── approve.py
│   ├── reject.py
│   ├── expire.py
│   ├── delete.py
│   ├── restore.py
│   ├── download.py
│   ├── verify.py
│   ├── query.py
│   ├── storage.py
│   └── validate.py
│
├── category/
│   ├── __init__.py
│   ├── create.py
│   ├── update.py
│   ├── delete.py
│   ├── restore.py
│   ├── hierarchy.py
│   ├── query.py
│   └── validate.py
│
├── bank_account/
│   ├── __init__.py
│   ├── create.py
│   ├── update.py
│   ├── delete.py
│   ├── restore.py
│   ├── verify.py
│   ├── primary.py
│   ├── sensitive.py
│   ├── query.py
│   └── validate.py
│
├── note/
│   ├── __init__.py
│   ├── create.py
│   ├── update.py
│   ├── delete.py
│   ├── restore.py
│   ├── pin.py
│   ├── visibility.py
│   ├── query.py
│   └── validate.py
│
├── setting/
│   ├── __init__.py
│   ├── get.py
│   ├── set.py
│   ├── reset.py
│   ├── ensure.py
│   └── validate.py
│
├── quota/
│   ├── __init__.py
│   ├── get.py
│   ├── set.py
│   ├── increment.py
│   ├── decrement.py
│   ├── enforce.py
│   ├── ensure.py
│   └── validate.py
│
├── import_export/
│   ├── __init__.py
│   ├── export.py
│   ├── import_.py
│   ├── parser.py
│   ├── serializer.py
│   └── validate.py
│
├── lifecycle/
│   ├── __init__.py
│   ├── activate.py
│   ├── deactivate.py
│   ├── block.py
│   ├── unblock.py
│   ├── archive.py
│   ├── restore.py
│   ├── transitions.py
│   └── validate.py
│
├── references/
│   ├── __init__.py
│   ├── procurement.py
│   ├── inventory.py
│   └── reporting.py
│
├── audit/
│   ├── __init__.py
│   └── supplier_audit.py
│
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── factories.py
    ├── unit/
    │   ├── __init__.py
    │   ├── test_supplier_services.py
    │   ├── test_contact_services.py
    │   ├── test_address_services.py
    │   ├── test_document_services.py
    │   ├── test_category_services.py
    │   ├── test_bank_account_services.py
    │   ├── test_note_services.py
    │   ├── test_setting_services.py
    │   ├── test_quota_services.py
    │   └── test_lifecycle_services.py
    ├── integration/
    │   ├── __init__.py
    │   ├── test_procurement_reference.py
    │   ├── test_inventory_reference.py
    │   └── test_audit_events.py
    └── isolation/
        ├── __init__.py
        ├── test_cross_tenant_supplier_services.py
        ├── test_cross_tenant_contact_services.py
        ├── test_cross_tenant_address_services.py
        ├── test_cross_tenant_document_services.py
        ├── test_cross_tenant_bank_account_services.py
        └── test_cross_tenant_note_services.py
