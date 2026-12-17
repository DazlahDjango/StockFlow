import type { SerializableApiError } from "@/services/warehouse";
import type { PaginationMeta } from "@/services/warehouse";
import type { Warehouse, Location, Assignment, Capacity, WarehouseSettings, LocationTreeResponse, LocationDefaultsResponse, CapacityUtilization } from "@/types/warehouse";

export interface RequestState {
    loading: boolean;
    submitting: boolean;
    error: SerializableApiError | null;
    lastUpdated: number | null;
}

export interface PaginatedState<T> extends RequestState {
    items: T[];
    pagination: PaginationMeta;
}

export interface EntityState<T> extends RequestState {
    entity: T | null;
}

export interface WarehouseState {
    warehouses: PaginatedState<Warehouse>;
    warehouse: EntityState<Warehouse>;
    locations: Record<string, PaginatedState<Location>>;
    location: Record<string, EntityState<Location>>;
    locationTree: Record<string, { data: LocationTreeResponse[]; loading: boolean; error: SerializableApiError | null; lastUpdated: number | null }>;
    locationDefaults: Record<string, { data: LocationDefaultsResponse | null; loading: boolean; error: SerializableApiError | null; lastUpdated: number | null }>;
    assignments: Record<string, PaginatedState<Assignment>>;
    assignment: Record<string, EntityState<Assignment>>;
    capacities: Record<string, PaginatedState<Capacity>>;
    capacity: Record<string, EntityState<Capacity>>;
    capacityUtilization: Record<string, { data: CapacityUtilization[]; loading: boolean; error: SerializableApiError | null; lastUpdated: number | null }>;
    settings: Record<string, EntityState<WarehouseSettings>>;
}