// frontend/src/store/suppliers/slices/index.ts

import { combineReducers } from "@reduxjs/toolkit";
import supplierReducer from "./supplier.slice";
import contactReducer from "./contact.slice";
import addressReducer from "./address.slice";
import documentReducer from "./document.slice";
import categoryReducer from "./category.slice";
import bankAccountReducer from "./bankAccount.slice";
import noteReducer from "./note.slice";
import settingReducer from "./setting.slice";
import quotaReducer from "./quota.slice";
import lookupReducer from "./lookup.slice";

export const suppliersReducers = combineReducers({
    suppliers: supplierReducer,
    contacts: contactReducer,
    addresses: addressReducer,
    documents: documentReducer,
    categories: categoryReducer,
    bankAccounts: bankAccountReducer,
    notes: noteReducer,
    settings: settingReducer,
    quotas: quotaReducer,
    lookup: lookupReducer,
});

export * from "./supplier.slice";
export * from "./contact.slice";
export * from "./address.slice";
export * from "./document.slice";
export * from "./category.slice";
export * from "./bankAccount.slice";
export * from "./note.slice";
export * from "./setting.slice";
export * from "./quota.slice";
export * from "./lookup.slice";
