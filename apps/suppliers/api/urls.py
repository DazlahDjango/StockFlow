from django.urls import include, path
from rest_framework_nested import routers

from apps.suppliers.api.views import (
    SupplierAddressViewSet,
    SupplierBankAccountViewSet,
    SupplierCategoryViewSet,
    SupplierContactViewSet,
    SupplierDocumentViewSet,
    SupplierImportExportViewSet,
    SupplierLifecycleViewSet,
    SupplierLookupViewSet,
    SupplierNoteViewSet,
    SupplierQuotaViewSet,
    SupplierSettingViewSet,
    SupplierViewSet,
)

__all__ = [
    "supplier_router",
    "supplier_contacts_router",
    "supplier_addresses_router",
    "supplier_documents_router",
    "supplier_bank_accounts_router",
    "supplier_notes_router",
    "supplier_urlpatterns",
]

supplier_router = routers.SimpleRouter(trailing_slash=True)
supplier_router.register(r"suppliers", SupplierViewSet, basename="supplier")
supplier_router.register(r"categories", SupplierCategoryViewSet, basename="supplier-category")
supplier_router.register(r"settings", SupplierSettingViewSet, basename="supplier-setting")
supplier_router.register(r"quotas", SupplierQuotaViewSet, basename="supplier-quota")
supplier_router.register(r"io", SupplierImportExportViewSet, basename="supplier-io")
supplier_router.register(r"lookup", SupplierLookupViewSet, basename="supplier-lookup")

supplier_contacts_router = routers.NestedSimpleRouter(supplier_router, r"suppliers", lookup="supplier")
supplier_contacts_router.register(r"contacts", SupplierContactViewSet, basename="supplier-contact")

supplier_addresses_router = routers.NestedSimpleRouter(supplier_router, r"suppliers", lookup="supplier")
supplier_addresses_router.register(r"addresses", SupplierAddressViewSet, basename="supplier-address")

supplier_documents_router = routers.NestedSimpleRouter(supplier_router, r"suppliers", lookup="supplier")
supplier_documents_router.register(r"documents", SupplierDocumentViewSet, basename="supplier-document")

supplier_bank_accounts_router = routers.NestedSimpleRouter(supplier_router, r"suppliers", lookup="supplier")
supplier_bank_accounts_router.register(r"bank-accounts", SupplierBankAccountViewSet, basename="supplier-bank-account")

supplier_notes_router = routers.NestedSimpleRouter(supplier_router, r"suppliers", lookup="supplier")
supplier_notes_router.register(r"notes", SupplierNoteViewSet, basename="supplier-note")

supplier_urlpatterns = [
    path("", include((supplier_router.urls, "suppliers"), namespace="v1")),
    path("", include((supplier_contacts_router.urls, "supplier-contacts"), namespace="v1-contacts")),
    path("", include((supplier_addresses_router.urls, "supplier-addresses"), namespace="v1-addresses")),
    path("", include((supplier_documents_router.urls, "supplier-documents"), namespace="v1-documents")),
    path("", include((supplier_bank_accounts_router.urls, "supplier-bank-accounts"), namespace="v1-bank-accounts")),
    path("", include((supplier_notes_router.urls, "supplier-notes"), namespace="v1-notes")),
]