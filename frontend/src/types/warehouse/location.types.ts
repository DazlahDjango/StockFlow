export type LocationType = "zone" | "rack" | "shelf" | "bin" | "staging" | "receiving" | "dispatch" | "returns" | "quarantine" | "transit";
export type LocationStatus = "active" | "inactive" | "blocked" | "archived";

export interface Location {
    id: number;
    tenant_id: string;
    warehouse_id: number;
    parent_id: number | null;
    code: string;
    slug: string;
    name: string;
    description: string;
    location_type: LocationType;
    status: LocationStatus;
    path: string;
    depth: number;
    sort_order: number;
    barcode: string;
    is_pickable: boolean;
    is_receivable: boolean;
    is_default_receiving: boolean;
    is_default_dispatch: boolean;
    is_default_returns: boolean;
    is_default_quarantine: boolean;
    metadata: Record<string, unknown>;
    children_count?: number;
    created_at: string;
    updated_at: string;
    created_by: number | null;
    updated_by: number | null;
}

export interface LocationCreatePayload {
    name: string;
    code?: string;
    slug?: string;
    location_type?: LocationType;
    parent?: number | null;
    description?: string;
    barcode?: string;
    is_pickable?: boolean;
    is_receivable?: boolean;
    metadata?: Record<string, unknown>;
}

export interface LocationUpdatePayload {
    name?: string;
    code?: string;
    slug?: string;
    location_type?: LocationType;
    status?: LocationStatus;
    description?: string;
    barcode?: string;
    is_pickable?: boolean;
    is_receivable?: boolean;
    sort_order?: number;
    metadata?: Record<string, unknown>;
}

export interface LocationTreeResponse {
    id: number;
    parent_id: number | null;
    code: string;
    slug: string;
    name: string;
    location_type: LocationType;
    status: LocationStatus;
    path: string;
    depth: number;
    sort_order: number;
}

export interface LocationDefaultsResponse {
    receiving: Location | null;
    dispatch: Location | null;
    returns: Location | null;
    quarantine: Location | null;
}