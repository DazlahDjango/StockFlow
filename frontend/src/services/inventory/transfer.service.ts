import { INVENTORY_API } from "@/constants/api/inventory";
import { InventoryBaseService, type InventoryPaginatedResult, type InventoryRequestOptions } from "./base.service";
import type { StockTransfer, CreateTransferPayload } from "@/types/inventory";

export class TransferService extends InventoryBaseService {
    async list(tenantSlug: string, filters?: Record<string, unknown>, options?: InventoryRequestOptions): Promise<InventoryPaginatedResult<StockTransfer>> {
        return this.requestPaginated<StockTransfer>({
            method: "GET",
            url: INVENTORY_API.transfer.list(tenantSlug),
            params: filters,
        }, options);
    }

    async detail(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockTransfer> {
        return this.request<StockTransfer>({
            method: "GET",
            url: INVENTORY_API.transfer.detail(tenantSlug, id),
        }, options);
    }

    async create(tenantSlug: string, payload: CreateTransferPayload, idempotencyKey: string, options?: InventoryRequestOptions): Promise<StockTransfer> {
        return this.request<StockTransfer>({
            method: "POST",
            url: INVENTORY_API.transfer.list(tenantSlug),
            data: payload,
            headers: { "Idempotency-Key": idempotencyKey },
        }, options);
    }

    async approve(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockTransfer> {
        return this.request<StockTransfer>({
            method: "POST",
            url: INVENTORY_API.transfer.approve(tenantSlug, id),
        }, options);
    }

    async complete(tenantSlug: string, id: string, idempotencyKey: string, options?: InventoryRequestOptions): Promise<StockTransfer> {
        return this.request<StockTransfer>({
            method: "POST",
            url: INVENTORY_API.transfer.complete(tenantSlug, id),
            headers: { "Idempotency-Key": idempotencyKey },
        }, options);
    }

    async cancel(tenantSlug: string, id: string, options?: InventoryRequestOptions): Promise<StockTransfer> {
        return this.request<StockTransfer>({
            method: "POST",
            url: INVENTORY_API.transfer.cancel(tenantSlug, id),
        }, options);
    }
}

export const transferService = new TransferService();