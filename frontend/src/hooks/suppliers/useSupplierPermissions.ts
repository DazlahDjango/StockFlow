// frontend/src/hooks/suppliers/useSupplierPermissions.ts

import { useMemo } from "react";
import type { SupplierPermissionActor } from "@/utils/suppliers";
import {
    canViewSupplier, canCreateSupplier, canUpdateSupplier, canDeleteSupplier, canManageLifecycle,
    canManageContacts, canManageAddresses, canManageDocuments, canApproveDocuments,
    canManageCategories, canManageBankAccounts, canViewSensitiveBankAccount,
    canManageNotes, canViewRestrictedNotes, canManageSettings, canManageQuotas,
    canExportSuppliers, canImportSuppliers, canUseLookup
} from "@/utils/suppliers";

export const useSupplierPermissions = (actor: SupplierPermissionActor | undefined) => {
    return useMemo(() => ({
        canView: canViewSupplier(actor),
        canCreate: canCreateSupplier(actor),
        canUpdate: canUpdateSupplier(actor),
        canDelete: canDeleteSupplier(actor),
        canManageLifecycle: canManageLifecycle(actor),
        canManageContacts: canManageContacts(actor),
        canManageAddresses: canManageAddresses(actor),
        canManageDocuments: canManageDocuments(actor),
        canApproveDocuments: canApproveDocuments(actor),
        canManageCategories: canManageCategories(actor),
        canManageBankAccounts: canManageBankAccounts(actor),
        canViewSensitiveBank: canViewSensitiveBankAccount(actor),
        canManageNotes: canManageNotes(actor),
        canViewRestrictedNotes: canViewRestrictedNotes(actor),
        canManageSettings: canManageSettings(actor),
        canManageQuotas: canManageQuotas(actor),
        canExport: canExportSuppliers(actor),
        canImport: canImportSuppliers(actor),
        canUseLookup: canUseLookup(actor),
    }), [actor]);
};