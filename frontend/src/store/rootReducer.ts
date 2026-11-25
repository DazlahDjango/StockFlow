import { combineReducers } from "@reduxjs/toolkit";
import { accountsReducer } from "@/store/accounts";
import { tenantsReducers } from "./tenants";

export const rootReducer = combineReducers({
    accounts: accountsReducer,
    tenants: tenantsReducers,
});