# apps/suppliers/services/__init__.py

from apps.suppliers.services.context import SupplierServiceContext, get_context, require_context
from apps.suppliers.services.helpers import (
    build_supplier_snapshot, coerce_bool, coerce_dict, coerce_int, coerce_list, coerce_str,
    diff_snapshots, extract_actor_metadata, normalize_code, normalize_email, normalize_phone,
    normalize_slug_value, paginate_queryset, resolve_tenant_id, safe_int,
)
from apps.suppliers.services.permissions import (
    assert_bank_sensitive_access, assert_can_create_supplier, assert_can_delete_supplier,
    assert_can_export, assert_can_import, assert_can_manage_categories, assert_can_manage_settings,
    assert_can_manage_quotas, assert_can_update_supplier, assert_can_view_supplier, assert_context,
    assert_export_allowed, assert_import_allowed, assert_same_tenant, assert_supplier_active,
    assert_supplier_mutable, assert_supplier_not_blocked, assert_supplier_not_deleted,
    assert_supplier_purchasable, assert_supplier_status_transition,
)
from apps.suppliers.services.filters import SupplierFilterSet, apply_supplier_filters
from apps.suppliers.services.pagination import SupplierPaginator, build_page_payload

from apps.suppliers.services.lifecycle import (
    activate_supplier, archive_supplier, block_supplier, can_transition, deactivate_supplier,
    resolve_target_status, restore_supplier, transition_supplier_status, unblock_supplier,
    validate_supplier_status_transition,
)

from apps.suppliers.services.supplier import (
    add_supplier_capability, add_supplier_tag, archive_supplier_record, bulk_update_suppliers,
    create_supplier, delete_supplier, ensure_supplier_code_available, ensure_supplier_name_available,
    ensure_supplier_slug_available, get_supplier, get_supplier_for_update, link_supplier_categories,
    list_suppliers, lookup_suppliers, remove_supplier_capability, remove_supplier_tag,
    resolve_supplier_code, restore_supplier_record, search_suppliers, set_preferred_supplier,
    set_supplier_metadata, soft_delete_supplier, supplier_exists, supplier_summary,
    unlink_supplier_categories, unset_preferred_supplier, update_supplier, update_supplier_status,
    validate_supplier_categories, validate_supplier_payload, validate_supplier_settings_compliance,
)

from apps.suppliers.services.contact import (
    create_contact, delete_contact, ensure_contact_email_unique, get_contact, get_primary_contact,
    list_contacts, list_primary_contacts, mark_contact_notify, restore_contact, search_contacts,
    set_primary_contact, unset_primary_contact, update_contact, validate_contact_payload,
    validate_primary_contact_transition, validate_supplier_contact_quota,
)

from apps.suppliers.services.address import (
    create_address, delete_address, get_address, get_default_address, list_addresses,
    list_default_addresses, restore_address, search_addresses, set_default_address,
    unset_default_address, update_address, validate_address_default_transition,
    validate_address_payload, validate_supplier_address_quota,
)

from apps.suppliers.services.document import (
    approve_document, build_document_download_url, delete_document, ensure_document_checksum_unique,
    expire_document, get_document, list_documents, list_expired_documents, list_expiring_documents,
    list_pending_documents, log_document_download, reject_document, replace_document,
    resolve_document_file_path, restore_document, search_documents, upload_document,
    validate_document_payload, validate_document_status_transition, validate_supplier_document_quota,
    validate_supplier_document_storage_quota, verify_document,
)

from apps.suppliers.services.category import (
    create_category, delete_category, ensure_category_slug_available, get_category, get_category_tree,
    list_categories, list_category_children, list_category_roots, move_category, restore_category,
    search_categories, update_category, validate_category_delete, validate_category_parent,
    validate_category_payload,
)

from apps.suppliers.services.bank_account import (
    create_bank_account, delete_bank_account, ensure_bank_account_number_unique, get_bank_account,
    get_primary_bank_account, list_bank_accounts, list_verified_bank_accounts,
    restore_bank_account, reveal_sensitive_bank_fields, search_bank_accounts,
    serialize_masked_bank_account, set_primary_bank_account, unset_primary_bank_account,
    update_bank_account, validate_bank_account_payload, validate_bank_account_primary_transition,
    validate_bank_account_quota, verify_bank_account,
)

from apps.suppliers.services.note import (
    change_note_visibility, create_note, delete_note, get_note, list_notes, list_pinned_notes,
    pin_note, restore_note, search_notes, unpin_note, update_note, validate_note_payload,
    validate_note_visibility,
)

from apps.suppliers.services.setting import (
    ensure_default_settings, get_all_settings, get_setting, get_settings_map, reset_setting,
    reset_settings, set_setting, set_settings, setting_enabled, validate_setting_key,
    validate_setting_value,
)

from apps.suppliers.services.quota import (
    decrement_usage, enforce_capacity, ensure_default_quotas, get_all_quotas, get_quota,
    get_quota_snapshot, has_capacity, increment_usage, reset_usage, set_quota_limit,
    set_quota_usage, validate_quota_key, validate_quota_limit, validate_quota_usage,
)

from apps.suppliers.services.import_export import (
    export_suppliers_csv, export_suppliers_json, import_suppliers_csv, import_suppliers_json,
    parse_csv, parse_json, serialize_supplier_row, serialize_supplier_rows, validate_export_request,
    validate_import_payload,
)

from apps.suppliers.services.references import (
    assert_supplier_usable_for_procurement, get_supplier_for_procurement, list_suppliers_for_procurement,
    supplier_capabilities_for_inventory, supplier_contact_for_inventory, supplier_for_inventory,
    supplier_metrics, suppliers_for_reporting,
)

from apps.suppliers.services.audit.supplier_audit import SupplierAudit, SUPPLIER_AUDIT_TARGET_PREFIX

__all__ = [
    "SupplierServiceContext", "get_context", "require_context",
    "build_supplier_snapshot", "coerce_bool", "coerce_dict", "coerce_int", "coerce_list", "coerce_str",
    "diff_snapshots", "extract_actor_metadata", "normalize_code", "normalize_email", "normalize_phone",
    "normalize_slug_value", "paginate_queryset", "resolve_tenant_id", "safe_int",
    "assert_bank_sensitive_access", "assert_can_create_supplier", "assert_can_delete_supplier",
    "assert_can_export", "assert_can_import", "assert_can_manage_categories", "assert_can_manage_settings",
    "assert_can_manage_quotas", "assert_can_update_supplier", "assert_can_view_supplier", "assert_context",
    "assert_export_allowed", "assert_import_allowed", "assert_same_tenant", "assert_supplier_active",
    "assert_supplier_mutable", "assert_supplier_not_blocked", "assert_supplier_not_deleted",
    "assert_supplier_purchasable", "assert_supplier_status_transition",
    "SupplierFilterSet", "apply_supplier_filters", "SupplierPaginator", "build_page_payload",
    "activate_supplier", "archive_supplier", "block_supplier", "can_transition", "deactivate_supplier",
    "resolve_target_status", "restore_supplier", "transition_supplier_status", "unblock_supplier",
    "validate_supplier_status_transition",
    "add_supplier_capability", "add_supplier_tag", "archive_supplier_record", "bulk_update_suppliers",
    "create_supplier", "delete_supplier", "ensure_supplier_code_available", "ensure_supplier_name_available",
    "ensure_supplier_slug_available", "get_supplier", "get_supplier_for_update", "link_supplier_categories",
    "list_suppliers", "lookup_suppliers", "remove_supplier_capability", "remove_supplier_tag",
    "resolve_supplier_code", "restore_supplier_record", "search_suppliers", "set_preferred_supplier",
    "set_supplier_metadata", "soft_delete_supplier", "supplier_exists", "supplier_summary",
    "unlink_supplier_categories", "unset_preferred_supplier", "update_supplier", "update_supplier_status",
    "validate_supplier_categories", "validate_supplier_payload", "validate_supplier_settings_compliance",
    "create_contact", "delete_contact", "ensure_contact_email_unique", "get_contact", "get_primary_contact",
    "list_contacts", "list_primary_contacts", "mark_contact_notify", "restore_contact", "search_contacts",
    "set_primary_contact", "unset_primary_contact", "update_contact", "validate_contact_payload",
    "validate_primary_contact_transition", "validate_supplier_contact_quota",
    "create_address", "delete_address", "get_address", "get_default_address", "list_addresses",
    "list_default_addresses", "restore_address", "search_addresses", "set_default_address",
    "unset_default_address", "update_address", "validate_address_default_transition",
    "validate_address_payload", "validate_supplier_address_quota",
    "approve_document", "build_document_download_url", "delete_document", "ensure_document_checksum_unique",
    "expire_document", "get_document", "list_documents", "list_expired_documents", "list_expiring_documents",
    "list_pending_documents", "log_document_download", "reject_document", "replace_document",
    "resolve_document_file_path", "restore_document", "search_documents", "upload_document",
    "validate_document_payload", "validate_document_status_transition", "validate_supplier_document_quota",
    "validate_supplier_document_storage_quota", "verify_document",
    "create_category", "delete_category", "ensure_category_slug_available", "get_category", "get_category_tree",
    "list_categories", "list_category_children", "list_category_roots", "move_category", "restore_category",
    "search_categories", "update_category", "validate_category_delete", "validate_category_parent",
    "validate_category_payload",
    "create_bank_account", "delete_bank_account", "ensure_bank_account_number_unique", "get_bank_account",
    "get_primary_bank_account", "list_bank_accounts", "list_verified_bank_accounts",
    "restore_bank_account", "reveal_sensitive_bank_fields", "search_bank_accounts",
    "serialize_masked_bank_account", "set_primary_bank_account", "unset_primary_bank_account",
    "update_bank_account", "validate_bank_account_payload", "validate_bank_account_primary_transition",
    "validate_bank_account_quota", "verify_bank_account",
    "change_note_visibility", "create_note", "delete_note", "get_note", "list_notes", "list_pinned_notes",
    "pin_note", "restore_note", "search_notes", "unpin_note", "update_note", "validate_note_payload",
    "validate_note_visibility",
    "ensure_default_settings", "get_all_settings", "get_setting", "get_settings_map", "reset_setting",
    "reset_settings", "set_setting", "set_settings", "setting_enabled", "validate_setting_key",
    "validate_setting_value",
    "decrement_usage", "enforce_capacity", "ensure_default_quotas", "get_all_quotas", "get_quota",
    "get_quota_snapshot", "has_capacity", "increment_usage", "reset_usage", "set_quota_limit",
    "set_quota_usage", "validate_quota_key", "validate_quota_limit", "validate_quota_usage",
    "export_suppliers_csv", "export_suppliers_json", "import_suppliers_csv", "import_suppliers_json",
    "parse_csv", "parse_json", "serialize_supplier_row", "serialize_supplier_rows", "validate_export_request",
    "validate_import_payload",
    "assert_supplier_usable_for_procurement", "get_supplier_for_procurement", "list_suppliers_for_procurement",
    "supplier_capabilities_for_inventory", "supplier_contact_for_inventory", "supplier_for_inventory",
    "supplier_metrics", "suppliers_for_reporting",
    "SupplierAudit", "SUPPLIER_AUDIT_TARGET_PREFIX",
]