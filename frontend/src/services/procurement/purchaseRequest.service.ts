import { PROCUREMENT_API } from "@/constants/api/procurement";
import type {
    PurchaseRequest,
    PurchaseRequestCancelInput,
    PurchaseRequestConvertInput,
    PurchaseRequestFilters,
    PurchaseRequestInput,
    PurchaseRequestListItem,
    PurchaseRequestUpdateInput,
} from "@/types/procurement";
import { ProcurementBaseService, type ProcurementPaginatedResult, type ProcurementRequestOptions } from "./base.service";

const toQueryParams = (filters?: PurchaseRequestFilters): Record<string, string | number | boolean> => {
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

class PurchaseRequestService extends ProcurementBaseService {
    async list(tenantSlug: string, filters?: PurchaseRequestFilters, options: ProcurementRequestOptions = {}): Promise<ProcurementPaginatedResult<PurchaseRequestListItem>> {
        return this.requestPaginated<PurchaseRequestListItem>({
            url: PROCUREMENT_API.purchaseRequest.list(tenantSlug),
            method: "GET",
            params: toQueryParams(filters),
        }, options);
    }

    async get(tenantSlug: string, requestId: number | string, options: ProcurementRequestOptions = {}): Promise<PurchaseRequest> {
        return this.request<PurchaseRequest>({
            url: PROCUREMENT_API.purchaseRequest.detail(tenantSlug, requestId),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, payload: PurchaseRequestInput, options: ProcurementRequestOptions = {}): Promise<PurchaseRequest> {
        return this.request<PurchaseRequest>({
            url: PROCUREMENT_API.purchaseRequest.list(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, requestId: number | string, payload: PurchaseRequestUpdateInput, options: ProcurementRequestOptions = {}): Promise<PurchaseRequest> {
        return this.request<PurchaseRequest>({
            url: PROCUREMENT_API.purchaseRequest.detail(tenantSlug, requestId),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, requestId: number | string, options: ProcurementRequestOptions = {}): Promise<void> {
        return this.requestVoid({
            url: PROCUREMENT_API.purchaseRequest.detail(tenantSlug, requestId),
            method: "DELETE",
        }, options);
    }

    async submit(tenantSlug: string, requestId: number | string, options: ProcurementRequestOptions = {}): Promise<PurchaseRequest> {
        return this.request<PurchaseRequest>({
            url: PROCUREMENT_API.purchaseRequest.submit(tenantSlug, requestId),
            method: "POST",
        }, options);
    }

    async cancel(tenantSlug: string, requestId: number | string, payload: PurchaseRequestCancelInput, options: ProcurementRequestOptions = {}): Promise<PurchaseRequest> {
        return this.request<PurchaseRequest>({
            url: PROCUREMENT_API.purchaseRequest.cancel(tenantSlug, requestId),
            method: "POST",
            data: payload,
        }, options);
    }

    async convert(tenantSlug: string, requestId: number | string, payload: PurchaseRequestConvertInput, options: ProcurementRequestOptions = {}): Promise<{ purchase_order_id: string; reference: string }> {
        return this.request<{ purchase_order_id: string; reference: string }>({
            url: PROCUREMENT_API.purchaseRequest.convert(tenantSlug, requestId),
            method: "POST",
            data: payload,
        }, options);
    }
}

export const purchaseRequestService = new PurchaseRequestService();