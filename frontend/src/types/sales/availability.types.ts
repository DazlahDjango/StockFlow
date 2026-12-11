// frontend/src/types/sales/availability.types.ts

export interface AvailabilitySnapshot {
    product_id: string | null;
    warehouse_id?: string | null;
    on_hand: string;
    inventory_reserved?: string;
    sales_reserved?: string;
    available_quantity: string;
}

export interface WarehouseAvailability {
    warehouse_id: string | null;
    on_hand: string;
    inventory_reserved: string;
    available_quantity: string;
}

export interface AvailabilityBulkRequest {
    product_ids: string[];
    warehouse_id?: string | null;
}

export interface AvailabilityBulkResponse {
    [productId: string]: AvailabilitySnapshot;
}

export interface AvailabilityCheckRequest {
    product_id: string | null;
    quantity: string;
    warehouse_id?: string | null;
}

export interface AvailabilityCheckResponse {
    available: boolean;
    available_quantity: string;
    requested: string;
    shortfall: string;
    backorder_permitted: boolean;
}

export interface InventorySnapshot {
    on_hand: string;
    reserved: string;
    available: string;
}

export interface AvailabilityFilters {
    warehouse_id?: string;
    product_ids?: string[];
}