import { PROCUREMENT_API } from "@/constants/api/procurement";
import type {
    PurchaseOrder,
    PurchaseOrderApproveInput,
    PurchaseOrderCancelInput,
    PurchaseOrderFilters,
    PurchaseOrderInput,
    PurchaseOrderListItem,
    PurchaseOrderRejectInput,
    PurchaseOrderUpdateInput,
} from "@/types/procurement";
import { ProcurementBaseService, type ProcurementPaginatedResult, type ProcurementRequestOptions } from "./base.service";

const toQueryParams = (filters?: PurchaseOrderFilters): Record<string, string | number | boolean> => {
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

class PurchaseOrderService extends ProcurementBaseService {
    async list(tenantSlug: string, filters?: PurchaseOrderFilters, options: ProcurementRequestOptions = {}): Promise<ProcurementPaginatedResult<PurchaseOrderListItem>> {
        return this.requestPaginated<PurchaseOrderListItem>({
            url: PROCUREMENT_API.purchaseOrder.list(tenantSlug),
            method: "GET",
            params: toQueryParams(filters),
        }, options);
    }

    async get(tenantSlug: string, orderId: number | string, options: ProcurementRequestOptions = {}): Promise<PurchaseOrder> {
        return this.request<PurchaseOrder>({
            url: PROCUREMENT_API.purchaseOrder.detail(tenantSlug, orderId),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, payload: PurchaseOrderInput, options: ProcurementRequestOptions = {}): Promise<PurchaseOrder> {
        return this.request<PurchaseOrder>({
            url: PROCUREMENT_API.purchaseOrder.list(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, orderId: number | string, payload: PurchaseOrderUpdateInput, options: ProcurementRequestOptions = {}): Promise<PurchaseOrder> {
        return this.request<PurchaseOrder>({
            url: PROCUREMENT_API.purchaseOrder.detail(tenantSlug, orderId),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, orderId: number | string, options: ProcurementRequestOptions = {}): Promise<void> {
        return this.requestVoid({
            url: PROCUREMENT_API.purchaseOrder.detail(tenantSlug, orderId),
            method: "DELETE",
        }, options);
    }

    async submit(tenantSlug: string, orderId: number | string, options: ProcurementRequestOptions = {}): Promise<PurchaseOrder> {
        return this.request<PurchaseOrder>({
            url: PROCUREMENT_API.purchaseOrder.submit(tenantSlug, orderId),
            method: "POST",
        }, options);
    }

    async approve(tenantSlug: string, orderId: number | string, payload: PurchaseOrderApproveInput = {}, options: ProcurementRequestOptions = {}): Promise<PurchaseOrder> {
        return this.request<PurchaseOrder>({
            url: PROCUREMENT_API.purchaseOrder.approve(tenantSlug, orderId),
            method: "POST",
            data: payload,
        }, options);
    }

    async reject(tenantSlug: string, orderId: number | string, payload: PurchaseOrderRejectInput, options: ProcurementRequestOptions = {}): Promise<PurchaseOrder> {
        return this.request<PurchaseOrder>({
            url: PROCUREMENT_API.purchaseOrder.reject(tenantSlug, orderId),
            method: "POST",
            data: payload,
        }, options);
    }

    async cancel(tenantSlug: string, orderId: number | string, payload: PurchaseOrderCancelInput, options: ProcurementRequestOptions = {}): Promise<PurchaseOrder> {
        return this.request<PurchaseOrder>({
            url: PROCUREMENT_API.purchaseOrder.cancel(tenantSlug, orderId),
            method: "POST",
            data: payload,
        }, options);
    }

    async close(tenantSlug: string, orderId: number | string, options: ProcurementRequestOptions = {}): Promise<PurchaseOrder> {
        return this.request<PurchaseOrder>({
            url: PROCUREMENT_API.purchaseOrder.close(tenantSlug, orderId),
            method: "POST",
        }, options);
    }
}

export const purchaseOrderService = new PurchaseOrderService();