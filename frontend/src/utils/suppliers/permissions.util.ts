// frontend/src/utils/suppliers/permissions.util.ts

export const SUPPLIER_PERMISSION_CODES = {
    supplierView: "supplier.supplier.view",
    supplierCreate: "supplier.supplier.create",
    supplierUpdate: "supplier.supplier.update",
    supplierDelete: "supplier.supplier.delete",
    supplierActivate: "supplier.supplier.activate",
    supplierDeactivate: "supplier.supplier.deactivate",
    supplierBlock: "supplier.supplier.block",
    supplierUnblock: "supplier.supplier.unblock",
    supplierArchive: "supplier.supplier.archive",
    supplierRestore: "supplier.supplier.restore",
    supplierSetPreferred: "supplier.supplier.set_preferred",
    supplierExport: "supplier.export",
    supplierImport: "supplier.import",
    contactView: "supplier.contact.view",
    contactCreate: "supplier.contact.create",
    contactUpdate: "supplier.contact.update",
    contactDelete: "supplier.contact.delete",
    contactSetPrimary: "supplier.contact.set_primary",
    addressView: "supplier.address.view",
    addressCreate: "supplier.address.create",
    addressUpdate: "supplier.address.update",
    addressDelete: "supplier.address.delete",
    addressSetDefault: "supplier.address.set_default",
    documentView: "supplier.document.view",
    documentUpload: "supplier.document.upload",
    documentReplace: "supplier.document.replace",
    documentDownload: "supplier.document.download",
    documentApprove: "supplier.document.approve",
    documentReject: "supplier.document.reject",
    documentDelete: "supplier.document.delete",
    categoryView: "supplier.category.view",
    categoryCreate: "supplier.category.create",
    categoryUpdate: "supplier.category.update",
    categoryDelete: "supplier.category.delete",
    bankAccountView: "supplier.bank_account.view",
    bankAccountViewSensitive: "supplier.bank_account.view_sensitive",
    bankAccountCreate: "supplier.bank_account.create",
    bankAccountUpdate: "supplier.bank_account.update",
    bankAccountVerify: "supplier.bank_account.verify",
    bankAccountDelete: "supplier.bank_account.delete",
    noteView: "supplier.note.view",
    noteViewRestricted: "supplier.note.view_restricted",
    noteViewFinance: "supplier.note.view_finance",
    noteCreate: "supplier.note.create",
    noteUpdate: "supplier.note.update",
    noteDelete: "supplier.note.delete",
    notePin: "supplier.note.pin",
    settingView: "supplier.setting.view",
    settingManage: "supplier.setting.manage",
    quotaView: "supplier.quota.view",
    quotaManage: "supplier.quota.manage",
    lookupView: "supplier.lookup.view",
    auditView: "supplier.audit.view",
} as const;

export type SupplierPermissionCode = typeof SUPPLIER_PERMISSION_CODES[keyof typeof SUPPLIER_PERMISSION_CODES];

export interface SupplierPermissionActor {
    is_tenant_owner?: boolean;
    is_tenant_admin?: boolean;
    is_platform_admin?: boolean;
    is_superuser?: boolean;
    permission_codes?: ReadonlySet<string> | string[];
}

function normalizeCodes(actor?: SupplierPermissionActor): Set<string> {
    const codes = actor?.permission_codes;
    if (!codes) return new Set();
    if (codes instanceof Set) return codes as Set<string>;
    return new Set(codes);
}

export function actorHasPermission(actor: SupplierPermissionActor | undefined, code: string): boolean {
    if (!actor) return false;
    if (actor.is_tenant_owner || actor.is_tenant_admin || actor.is_platform_admin || actor.is_superuser) return true;
    return normalizeCodes(actor).has(code);
}

export function actorHasAnyPermission(actor: SupplierPermissionActor | undefined, codes: string[]): boolean {
    if (!actor) return false;
    if (actor.is_tenant_owner || actor.is_tenant_admin || actor.is_platform_admin || actor.is_superuser) return true;
    const set = normalizeCodes(actor);
    return codes.some((code) => set.has(code));
}

export function canViewSupplier(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [SUPPLIER_PERMISSION_CODES.supplierView, SUPPLIER_PERMISSION_CODES.lookupView]);
}

export function canCreateSupplier(actor?: SupplierPermissionActor): boolean {
    return actorHasPermission(actor, SUPPLIER_PERMISSION_CODES.supplierCreate);
}

export function canUpdateSupplier(actor?: SupplierPermissionActor): boolean {
    return actorHasPermission(actor, SUPPLIER_PERMISSION_CODES.supplierUpdate);
}

export function canDeleteSupplier(actor?: SupplierPermissionActor): boolean {
    return actorHasPermission(actor, SUPPLIER_PERMISSION_CODES.supplierDelete);
}

export function canManageLifecycle(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [
        SUPPLIER_PERMISSION_CODES.supplierActivate,
        SUPPLIER_PERMISSION_CODES.supplierDeactivate,
        SUPPLIER_PERMISSION_CODES.supplierBlock,
        SUPPLIER_PERMISSION_CODES.supplierUnblock,
        SUPPLIER_PERMISSION_CODES.supplierArchive,
        SUPPLIER_PERMISSION_CODES.supplierRestore,
    ]);
}

export function canManageContacts(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [
        SUPPLIER_PERMISSION_CODES.contactCreate,
        SUPPLIER_PERMISSION_CODES.contactUpdate,
        SUPPLIER_PERMISSION_CODES.contactDelete,
        SUPPLIER_PERMISSION_CODES.contactSetPrimary,
    ]);
}

export function canManageAddresses(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [
        SUPPLIER_PERMISSION_CODES.addressCreate,
        SUPPLIER_PERMISSION_CODES.addressUpdate,
        SUPPLIER_PERMISSION_CODES.addressDelete,
        SUPPLIER_PERMISSION_CODES.addressSetDefault,
    ]);
}

export function canManageDocuments(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [
        SUPPLIER_PERMISSION_CODES.documentUpload,
        SUPPLIER_PERMISSION_CODES.documentReplace,
        SUPPLIER_PERMISSION_CODES.documentDelete,
    ]);
}

export function canApproveDocuments(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [SUPPLIER_PERMISSION_CODES.documentApprove, SUPPLIER_PERMISSION_CODES.documentReject]);
}

export function canManageCategories(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [
        SUPPLIER_PERMISSION_CODES.categoryCreate,
        SUPPLIER_PERMISSION_CODES.categoryUpdate,
        SUPPLIER_PERMISSION_CODES.categoryDelete,
    ]);
}

export function canManageBankAccounts(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [
        SUPPLIER_PERMISSION_CODES.bankAccountCreate,
        SUPPLIER_PERMISSION_CODES.bankAccountUpdate,
        SUPPLIER_PERMISSION_CODES.bankAccountDelete,
        SUPPLIER_PERMISSION_CODES.bankAccountVerify,
    ]);
}

export function canViewSensitiveBankAccount(actor?: SupplierPermissionActor): boolean {
    return actorHasPermission(actor, SUPPLIER_PERMISSION_CODES.bankAccountViewSensitive);
}

export function canManageNotes(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [
        SUPPLIER_PERMISSION_CODES.noteCreate,
        SUPPLIER_PERMISSION_CODES.noteUpdate,
        SUPPLIER_PERMISSION_CODES.noteDelete,
        SUPPLIER_PERMISSION_CODES.notePin,
    ]);
}

export function canViewRestrictedNotes(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [SUPPLIER_PERMISSION_CODES.noteViewRestricted, SUPPLIER_PERMISSION_CODES.noteViewFinance]);
}

export function canManageSettings(actor?: SupplierPermissionActor): boolean {
    return actorHasPermission(actor, SUPPLIER_PERMISSION_CODES.settingManage);
}

export function canManageQuotas(actor?: SupplierPermissionActor): boolean {
    return actorHasPermission(actor, SUPPLIER_PERMISSION_CODES.quotaManage);
}

export function canExportSuppliers(actor?: SupplierPermissionActor): boolean {
    return actorHasPermission(actor, SUPPLIER_PERMISSION_CODES.supplierExport);
}

export function canImportSuppliers(actor?: SupplierPermissionActor): boolean {
    return actorHasPermission(actor, SUPPLIER_PERMISSION_CODES.supplierImport);
}

export function canUseLookup(actor?: SupplierPermissionActor): boolean {
    return actorHasAnyPermission(actor, [SUPPLIER_PERMISSION_CODES.lookupView, SUPPLIER_PERMISSION_CODES.supplierView]);
}