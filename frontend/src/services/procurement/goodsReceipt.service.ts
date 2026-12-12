import { PROCUREMENT_API } from "@/constants/api/procurement";
import type {
    GoodsReceipt,
    GoodsReceiptCancelInput,
    GoodsReceiptFilters,
    GoodsReceiptInput,
    GoodsReceiptListItem,
    GoodsReceiptReverseInput,
    GoodsReceiptUpdateInput,
} from "@/types/procurement";
import { ProcurementBaseService, type ProcurementPaginatedResult, type ProcurementRequestOptions } from "./base.service";

const toQueryParams = (filters?: GoodsReceiptFilters): Record<string, string | number | boolean> => {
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

class GoodsReceiptService extends ProcurementBaseService {
    async list(tenantSlug: string, filters?: GoodsReceiptFilters, options: ProcurementRequestOptions = {}): Promise<ProcurementPaginatedResult<GoodsReceiptListItem>> {
        return this.requestPaginated<GoodsReceiptListItem>({
            url: PROCUREMENT_API.goodsReceipt.list(tenantSlug),
            method: "GET",
            params: toQueryParams(filters),
        }, options);
    }

    async get(tenantSlug: string, receiptId: number | string, options: ProcurementRequestOptions = {}): Promise<GoodsReceipt> {
        return this.request<GoodsReceipt>({
            url: PROCUREMENT_API.goodsReceipt.detail(tenantSlug, receiptId),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, payload: GoodsReceiptInput, options: ProcurementRequestOptions = {}): Promise<GoodsReceipt> {
        return this.request<GoodsReceipt>({
            url: PROCUREMENT_API.goodsReceipt.list(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, receiptId: number | string, payload: GoodsReceiptUpdateInput, options: ProcurementRequestOptions = {}): Promise<GoodsReceipt> {
        return this.request<GoodsReceipt>({
            url: PROCUREMENT_API.goodsReceipt.detail(tenantSlug, receiptId),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, receiptId: number | string, options: ProcurementRequestOptions = {}): Promise<void> {
        return this.requestVoid({
            url: PROCUREMENT_API.goodsReceipt.detail(tenantSlug, receiptId),
            method: "DELETE",
        }, options);
    }

    async post(tenantSlug: string, receiptId: number | string, options: ProcurementRequestOptions = {}): Promise<GoodsReceipt> {
        return this.request<GoodsReceipt>({
            url: PROCUREMENT_API.goodsReceipt.post(tenantSlug, receiptId),
            method: "POST",
        }, options);
    }

    async cancel(tenantSlug: string, receiptId: number | string, payload: GoodsReceiptCancelInput, options: ProcurementRequestOptions = {}): Promise<GoodsReceipt> {
        return this.request<GoodsReceipt>({
            url: PROCUREMENT_API.goodsReceipt.cancel(tenantSlug, receiptId),
            method: "POST",
            data: payload,
        }, options);
    }

    async reverse(tenantSlug: string, receiptId: number | string, payload: GoodsReceiptReverseInput, options: ProcurementRequestOptions = {}): Promise<GoodsReceipt> {
        return this.request<GoodsReceipt>({
            url: PROCUREMENT_API.goodsReceipt.reverse(tenantSlug, receiptId),
            method: "POST",
            data: payload,
        }, options);
    }
}

export const goodsReceiptService = new GoodsReceiptService();