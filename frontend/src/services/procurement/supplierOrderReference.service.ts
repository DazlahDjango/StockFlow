import { PROCUREMENT_API } from "@/constants/api/procurement";
import type {
    SupplierOrderReference,
    SupplierOrderReferenceFilters,
    SupplierOrderReferenceInput,
    SupplierOrderReferenceUpdateInput,
} from "@/types/procurement";
import { ProcurementBaseService, type ProcurementPaginatedResult, type ProcurementRequestOptions } from "./base.service";

const toQueryParams = (filters?: SupplierOrderReferenceFilters): Record<string, string | number | boolean> => {
    if (!filters) {
        return {};
    }
    const params: Record<string, string | number | boolean> = {};
    for (const [key, value] of Object.entries(filters)) {
        if (value === undefined || value === null || value === "") {
            continue;
        }
        if (Array.isArray(value)) {
            if (value.length === 0) {
                continue;
            }
            params[key] = value.join(",");
            continue;
        }
        params[key] = value as string | number | boolean;
    }
    return params;
};

class SupplierOrderReferenceService extends ProcurementBaseService {
    async list(tenantSlug: string, filters?: SupplierOrderReferenceFilters, options: ProcurementRequestOptions = {}): Promise<ProcurementPaginatedResult<SupplierOrderReference>> {
        return this.requestPaginated<SupplierOrderReference>({
            url: PROCUREMENT_API.supplierReference.list(tenantSlug),
            method: "GET",
            params: toQueryParams(filters),
        }, options);
    }

    async get(tenantSlug: string, referenceId: number | string, options: ProcurementRequestOptions = {}): Promise<SupplierOrderReference> {
        return this.request<SupplierOrderReference>({
            url: PROCUREMENT_API.supplierReference.detail(tenantSlug, referenceId),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, payload: SupplierOrderReferenceInput, options: ProcurementRequestOptions = {}): Promise<SupplierOrderReference> {
        return this.request<SupplierOrderReference>({
            url: PROCUREMENT_API.supplierReference.list(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, referenceId: number | string, payload: SupplierOrderReferenceUpdateInput, options: ProcurementRequestOptions = {}): Promise<SupplierOrderReference> {
        return this.request<SupplierOrderReference>({
            url: PROCUREMENT_API.supplierReference.detail(tenantSlug, referenceId),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, referenceId: number | string, options: ProcurementRequestOptions = {}): Promise<void> {
        return this.requestVoid({
            url: PROCUREMENT_API.supplierReference.detail(tenantSlug, referenceId),
            method: "DELETE",
        }, options);
    }
}

export const supplierOrderReferenceService = new SupplierOrderReferenceService();