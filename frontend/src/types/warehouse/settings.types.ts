export type LocationCapacityEnforcement = "disabled" | "warn" | "block";
export type LocationCodeStrategy = "auto_sequential" | "auto_hierarchical" | "manual";

export interface WarehouseSettings {
    id: number;
    tenant_id: string;
    warehouse_id: number;
    allow_negative_stock: boolean;
    require_location_on_movement: boolean;
    require_bin_on_movement: boolean;
    require_assignment_for_operations: boolean;
    location_capacity_enforcement: LocationCapacityEnforcement;
    location_code_strategy: LocationCodeStrategy;
    default_receiving_location: number | null;
    default_dispatch_location: number | null;
    default_returns_location: number | null;
    default_quarantine_location: number | null;
    barcode_prefix: string;
    label_template: string;
    operating_hours: Record<string, unknown>;
    custom_labels: Record<string, string>;
    custom_units: Record<string, string>;
    custom_priorities: Record<string, string>;
    custom_settings: Record<string, unknown>;
    created_at: string;
    updated_at: string;
    created_by: number | null;
    updated_by: number | null;
}

export interface SettingsUpdatePayload {
    allow_negative_stock?: boolean;
    require_location_on_movement?: boolean;
    require_bin_on_movement?: boolean;
    require_assignment_for_operations?: boolean;
    location_capacity_enforcement?: LocationCapacityEnforcement;
    location_code_strategy?: LocationCodeStrategy;
    default_receiving_location?: number | null;
    default_dispatch_location?: number | null;
    default_returns_location?: number | null;
    default_quarantine_location?: number | null;
    barcode_prefix?: string;
    label_template?: string;
    operating_hours?: Record<string, unknown>;
    custom_labels?: Record<string, string>;
    custom_units?: Record<string, string>;
    custom_priorities?: Record<string, string>;
    custom_settings?: Record<string, unknown>;
}

export interface SettingsSetDefaultLocationPayload {
    role: "receiving" | "dispatch" | "returns" | "quarantine";
    location?: number | null;
}

export interface SettingsCustomMapPayload {
    field: "operating_hours" | "custom_labels" | "custom_units" | "custom_priorities" | "custom_settings";
    mapping: Record<string, unknown>;
}