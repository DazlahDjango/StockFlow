// frontend/src/types/suppliers/lookup.types.ts

import type { SupplierStatus, SupplierType } from "./supplier.types";

export interface SupplierLookupItem {
    id: number;
    code: string;
    name: string;
    status: SupplierStatus;
    type: SupplierType;
}

export interface SupplierLookupResponse {
    id: number;
    code: string;
    name: string;
    status: SupplierStatus;
    type: SupplierType;
}