import { combineReducers } from "@reduxjs/toolkit";
import { accountsReducer } from "@/store/accounts";
import { tenantsReducers } from "./tenants";
import { warehouseReducers } from "@/store/warehouse";
import { catalogReducer } from "@/store/catalog";
import { salesReducer } from "./sales";
import { suppliersReducers } from "./suppliers";
import { procurementReducer } from "./procurement";

export const rootReducer = combineReducers({
    accounts: accountsReducer,
    tenants: tenantsReducers,
    warehouse: warehouseReducers,
    catalog: catalogReducer,
    sales: salesReducer,
    suppliers: suppliersReducers,
    procurement: procurementReducer,
});