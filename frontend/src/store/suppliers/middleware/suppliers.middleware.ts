// frontend/src/store/suppliers/middleware/suppliers.middleware.ts

import { isAnyOf, type Middleware } from "@reduxjs/toolkit";
import {
    fetchSuppliers, fetchSupplierDetail, fetchSupplierSummary, createSupplier, updateSupplier,
    deleteSupplier, softDeleteSupplier, bulkUpdateSuppliers, activateSupplier, deactivateSupplier,
    blockSupplier, unblockSupplier, archiveSupplier, restoreSupplier, changeSupplierStatus,
    setPreferredSupplier, unsetPreferredSupplier, addSupplierCapability, removeSupplierCapability,
    addSupplierTag, removeSupplierTag, setSupplierMetadata, linkSupplierCategories, unlinkSupplierCategories
} from "../slices/supplier.slice";
import {
    fetchContacts, fetchContactDetail, createContact, updateContact, deleteContact,
    restoreContact, setPrimaryContact, unsetPrimaryContact
} from "../slices/contact.slice";
import {
    fetchAddresses, fetchAddressDetail, createAddress, updateAddress, deleteAddress,
    restoreAddress, setDefaultAddress, unsetDefaultAddress
} from "../slices/address.slice";
import {
    fetchDocuments, fetchDocumentDetail, createDocument, updateDocument, deleteDocument,
    restoreDocument, replaceDocument, approveDocument, rejectDocument, expireDocument, verifyDocument
} from "../slices/document.slice";
import {
    fetchCategories, fetchCategoryTree, fetchCategoryDetail, createCategory, updateCategory,
    deleteCategory, restoreCategory, moveCategory
} from "../slices/category.slice";
import {
    fetchBankAccounts, fetchBankAccountDetail, fetchBankAccountSensitive, createBankAccount,
    updateBankAccount, deleteBankAccount, restoreBankAccount, setPrimaryBankAccount,
    unsetPrimaryBankAccount, verifyBankAccount
} from "../slices/bankAccount.slice";
import {
    fetchNotes, fetchNoteDetail, createNote, updateNote, deleteNote, restoreNote,
    pinNote, unpinNote, changeNoteVisibility
} from "../slices/note.slice";
import {
    fetchSettings, fetchSettingDetail, setSettingValue, resetSettingValue, bulkSetSettings,
    resetAllSettings, ensureDefaultSettings
} from "../slices/setting.slice";
import {
    fetchQuotas, fetchQuotaSnapshot, fetchQuotaDetail, setQuotaLimit, setQuotaUsage,
    incrementQuota, decrementQuota, resetQuota, ensureDefaultQuotas
} from "../slices/quota.slice";

export const suppliersMiddleware: Middleware = () => (next) => (action) => {
    const result = next(action);

    if (isAnyOf(
        fetchSuppliers.rejected, fetchSupplierDetail.rejected, fetchSupplierSummary.rejected, createSupplier.rejected,
        updateSupplier.rejected, deleteSupplier.rejected, softDeleteSupplier.rejected, bulkUpdateSuppliers.rejected,
        activateSupplier.rejected, deactivateSupplier.rejected, blockSupplier.rejected, unblockSupplier.rejected,
        archiveSupplier.rejected, restoreSupplier.rejected, changeSupplierStatus.rejected, setPreferredSupplier.rejected,
        unsetPreferredSupplier.rejected, addSupplierCapability.rejected, removeSupplierCapability.rejected, addSupplierTag.rejected,
        removeSupplierTag.rejected, setSupplierMetadata.rejected, linkSupplierCategories.rejected, unlinkSupplierCategories.rejected,
        fetchContacts.rejected, fetchContactDetail.rejected, createContact.rejected, updateContact.rejected, deleteContact.rejected,
        restoreContact.rejected, setPrimaryContact.rejected, unsetPrimaryContact.rejected,
        fetchAddresses.rejected, fetchAddressDetail.rejected, createAddress.rejected, updateAddress.rejected, deleteAddress.rejected,
        restoreAddress.rejected, setDefaultAddress.rejected, unsetDefaultAddress.rejected,
        fetchDocuments.rejected, fetchDocumentDetail.rejected, createDocument.rejected, updateDocument.rejected, deleteDocument.rejected,
        restoreDocument.rejected, replaceDocument.rejected, approveDocument.rejected, rejectDocument.rejected, expireDocument.rejected, verifyDocument.rejected,
        fetchCategories.rejected, fetchCategoryTree.rejected, fetchCategoryDetail.rejected, createCategory.rejected, updateCategory.rejected,
        deleteCategory.rejected, restoreCategory.rejected, moveCategory.rejected,
        fetchBankAccounts.rejected, fetchBankAccountDetail.rejected, fetchBankAccountSensitive.rejected, createBankAccount.rejected,
        updateBankAccount.rejected, deleteBankAccount.rejected, restoreBankAccount.rejected, setPrimaryBankAccount.rejected,
        unsetPrimaryBankAccount.rejected, verifyBankAccount.rejected,
        fetchNotes.rejected, fetchNoteDetail.rejected, createNote.rejected, updateNote.rejected, deleteNote.rejected, restoreNote.rejected,
        pinNote.rejected, unpinNote.rejected, changeNoteVisibility.rejected,
        fetchSettings.rejected, fetchSettingDetail.rejected, setSettingValue.rejected, resetSettingValue.rejected, bulkSetSettings.rejected,
        resetAllSettings.rejected, ensureDefaultSettings.rejected,
        fetchQuotas.rejected, fetchQuotaSnapshot.rejected, fetchQuotaDetail.rejected, setQuotaLimit.rejected, setQuotaUsage.rejected,
        incrementQuota.rejected, decrementQuota.rejected, resetQuota.rejected, ensureDefaultQuotas.rejected
    )(action)) {
        const errorMessage = action.payload as string;
        if (errorMessage?.includes("quota") || errorMessage?.includes("limit")) {
            console.warn("[Suppliers Middleware] Quota warning triggered:", errorMessage);
        }
    }

    return result;
};