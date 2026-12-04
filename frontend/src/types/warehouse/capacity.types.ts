export type CapacityUnit = "unit" | "volume" | "weight" | "pallet" | "custom";

export interface Capacity {
    id: number;
    tenant_id: string;
    warehouse_id: number;
    location_id: number | null;
    unit: CapacityUnit;
    custom_unit: string;
    capacity: string;
    used: string;
    remaining: string;
    utilization_ratio: number;
    is_enabled: boolean;
    notes: string;
    metadata: Record<string, unknown>;
    created_at: string;
    updated_at: string;
    created_by: number | null;
    updated_by: number | null;
}

export interface CapacityCreatePayload {
    location?: number | null;
    unit?: CapacityUnit;
    custom_unit?: string;
    capacity: string | number;
    notes?: string;
    metadata?: Record<string, unknown>;
}

export interface CapacityUpdateLimitPayload {
    capacity: string | number;
}

export interface CapacityAdjustPayload {
    requested: string | number;
}

export interface CapacityUtilization {
    capacity_id: number;
    location_id: number | null;
    unit: CapacityUnit;
    custom_unit: string;
    capacity: string;
    used: string;
    remaining: string;
    utilization_ratio: number;
}