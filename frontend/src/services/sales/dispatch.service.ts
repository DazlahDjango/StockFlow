// frontend/src/services/sales/dispatch.service.ts

import { SALES_API } from "@/constants/api/sales";
import type {
    Dispatch,
    DispatchCancelPayload,
    DispatchCreatePayload,
    DispatchDeliverPayload,
    DispatchFailPayload,
    DispatchFilters,
    DispatchListItem,
    DispatchStatus,
} from "@/types/sales";
import { buildSalesQuery, SalesBaseService, type SalesPaginatedResult, type SalesRequestOptions } from "./base.service";

export class DispatchService extends SalesBaseService {
    async list(tenantSlug: string, filters: DispatchFilters = {}, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<DispatchListItem>> {
        return this.requestPaginated<DispatchListItem>({ url: SALES_API.dispatches(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async get(tenantSlug: string, dispatchId: string, options: SalesRequestOptions = {}): Promise<Dispatch> {
        return this.request<Dispatch>({ url: SALES_API.dispatchDetail(tenantSlug, dispatchId), method: "GET" }, options);
    }

    async create(tenantSlug: string, payload: DispatchCreatePayload, options: SalesRequestOptions = {}): Promise<Dispatch> {
        return this.request<Dispatch>({ url: SALES_API.dispatches(tenantSlug), method: "POST", data: payload }, options);
    }

    async markReady(tenantSlug: string, dispatchId: string, options: SalesRequestOptions = {}): Promise<Dispatch> {
        return this.request<Dispatch>({ url: SALES_API.dispatchReady(tenantSlug, dispatchId), method: "POST", data: {} }, options);
    }

    async markInTransit(tenantSlug: string, dispatchId: string, options: SalesRequestOptions = {}): Promise<Dispatch> {
        return this.request<Dispatch>({ url: SALES_API.dispatchInTransit(tenantSlug, dispatchId), method: "POST", data: {} }, options);
    }

    async markDelivered(tenantSlug: string, dispatchId: string, payload: DispatchDeliverPayload = {}, options: SalesRequestOptions = {}): Promise<Dispatch> {
        return this.request<Dispatch>({ url: SALES_API.dispatchDelivered(tenantSlug, dispatchId), method: "POST", data: payload }, options);
    }

    async markFailed(tenantSlug: string, dispatchId: string, payload: DispatchFailPayload, options: SalesRequestOptions = {}): Promise<Dispatch> {
        return this.request<Dispatch>({ url: SALES_API.dispatchFailed(tenantSlug, dispatchId), method: "POST", data: payload }, options);
    }

    async cancel(tenantSlug: string, dispatchId: string, payload: DispatchCancelPayload, options: SalesRequestOptions = {}): Promise<Dispatch> {
        return this.request<Dispatch>({ url: SALES_API.dispatchCancel(tenantSlug, dispatchId), method: "POST", data: payload }, options);
    }
}

export const dispatchService = new DispatchService();

export type { DispatchStatus };