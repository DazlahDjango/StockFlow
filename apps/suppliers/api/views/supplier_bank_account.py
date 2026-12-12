# apps/suppliers/api/views/supplier_bank_account.py

from rest_framework.decorators import action

from apps.suppliers.api.filters import SupplierBankAccountFilter
from apps.suppliers.api.permissions import (
    CanManageSupplierBankAccounts,
    CanUpdateSupplier,
    CanViewSupplier,
    CanViewSupplierBankAccountSensitive,
    IsSupplierTenantMember,
)
from apps.suppliers.api.serializers import (
    SupplierBankAccountCreateSerializer,
    SupplierBankAccountDetailSerializer,
    SupplierBankAccountListSerializer,
    SupplierBankAccountSensitiveSerializer,
    SupplierBankAccountUpdateSerializer,
)
from apps.suppliers.api.views.base import SupplierNestedViewSet
from apps.suppliers.models import SupplierBankAccount
from apps.suppliers.services.bank_account import (
    create_bank_account,
    delete_bank_account,
    get_bank_account,
    list_bank_accounts,
    restore_bank_account,
    reveal_sensitive_bank_fields,
    set_primary_bank_account,
    unset_primary_bank_account,
    update_bank_account,
    verify_bank_account,
)

__all__ = ["SupplierBankAccountViewSet"]


class SupplierBankAccountViewSet(SupplierNestedViewSet):
    queryset = SupplierBankAccount.objects.none()
    permission_classes = (IsSupplierTenantMember, CanViewSupplier)
    filter_backends = (SupplierBankAccountFilter,)
    filter_class = SupplierBankAccountFilter
    lookup_url_kwarg = "account_id"

    serializer_class_map = {
        "list": SupplierBankAccountListSerializer,
        "retrieve": SupplierBankAccountDetailSerializer,
        "create": SupplierBankAccountCreateSerializer,
        "update": SupplierBankAccountUpdateSerializer,
        "partial_update": SupplierBankAccountUpdateSerializer,
        "sensitive": SupplierBankAccountSensitiveSerializer,
    }

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "restore"):
            return (IsSupplierTenantMember(), CanManageSupplierBankAccounts())
        if self.action in ("set_primary", "unset_primary", "verify"):
            return (IsSupplierTenantMember(), CanManageSupplierBankAccounts())
        if self.action == "sensitive":
            return (IsSupplierTenantMember(), CanViewSupplierBankAccountSensitive())
        return (IsSupplierTenantMember(), CanViewSupplier())

    def list(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        accounts = self.service_call(list_bank_accounts, supplier=supplier)
        page = int(request.query_params.get("page", 1) or 1)
        page_size = int(request.query_params.get("page_size", 25) or 25)
        return self.paginated_list(accounts, serializer_class=SupplierBankAccountListSerializer, page=page, page_size=page_size)
        
    def retrieve(self, request, supplier_id=None, account_id=None):
        account = self.service_call(get_bank_account, account_id=account_id)
        return self.success(SupplierBankAccountDetailSerializer(account, context=self.get_serializer_context()).data)

    def create(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        serializer = SupplierBankAccountCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        account = self.service_call(create_bank_account, supplier=supplier, payload=serializer.validated_data)
        return self.created(SupplierBankAccountDetailSerializer(account, context=self.get_serializer_context()).data)

    def update(self, request, supplier_id=None, account_id=None):
        account = self.service_call(get_bank_account, account_id=account_id)
        serializer = SupplierBankAccountUpdateSerializer(data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        account = self.service_call(update_bank_account, account=account, payload=serializer.validated_data)
        return self.success(SupplierBankAccountDetailSerializer(account, context=self.get_serializer_context()).data)

    def partial_update(self, request, supplier_id=None, account_id=None):
        account = self.service_call(get_bank_account, account_id=account_id)
        serializer = SupplierBankAccountUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        account = self.service_call(update_bank_account, account=account, payload=serializer.validated_data)
        return self.success(SupplierBankAccountDetailSerializer(account, context=self.get_serializer_context()).data)

    def destroy(self, request, supplier_id=None, account_id=None):
        account = self.service_call(get_bank_account, account_id=account_id)
        self.service_call(delete_bank_account, account=account)
        return self.no_content()

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, supplier_id=None, account_id=None):
        account = self.service_call(get_bank_account, account_id=account_id, include_deleted=True)
        account = self.service_call(restore_bank_account, account=account)
        return self.success(SupplierBankAccountDetailSerializer(account, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="primary/set")
    def set_primary(self, request, supplier_id=None, account_id=None):
        supplier = self.get_parent_supplier()
        account = self.service_call(get_bank_account, account_id=account_id)
        account = self.service_call(set_primary_bank_account, supplier=supplier, account=account)
        return self.success(SupplierBankAccountDetailSerializer(account, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="primary/unset")
    def unset_primary(self, request, supplier_id=None, account_id=None):
        supplier = self.get_parent_supplier()
        account = self.service_call(get_bank_account, account_id=account_id)
        account = self.service_call(unset_primary_bank_account, supplier=supplier, account=account)
        return self.success(SupplierBankAccountDetailSerializer(account, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="verify")
    def verify(self, request, supplier_id=None, account_id=None):
        account = self.service_call(get_bank_account, account_id=account_id)
        account = self.service_call(verify_bank_account, account=account)
        return self.success(SupplierBankAccountDetailSerializer(account, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["get"], url_path="sensitive")
    def sensitive(self, request, supplier_id=None, account_id=None):
        account = self.service_call(get_bank_account, account_id=account_id)
        payload = self.service_call(reveal_sensitive_bank_fields, account=account)
        return self.success(payload)