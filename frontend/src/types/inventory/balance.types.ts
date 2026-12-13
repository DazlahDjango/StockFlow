export interface StockBalance {
    id: string;
    product: string;
    warehouse: string;
    quantity_on_hand: string;
    quantity_reserved: string;
    available: string;
    last_movement: string | null;
    updated_at: string;
}

export interface AvailabilitySnapshot {
    product_id: string;
    warehouse_id: string;
    on_hand: string;
    reserved: string;
    available: string;
    incoming: string;
}