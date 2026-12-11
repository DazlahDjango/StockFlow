// frontend/src/services/sales/order_cancellation.service.ts

import { SALES_API } from "@/constants/api/sales";
import type {
    Cancellation,
    CancellationApprovePayload,
    CancellationFilters,
    CancellationListItem,
    CancellationReason,
    CancellationRejectPayload,
    CancellationRequestPayload,
    CancellationStatus,
    SalesOrder,
} from "@/types/sales";
import { buildSalesQuery, SalesBaseService, type SalesPaginatedResult, type SalesRequestOptions } from "./base.service";

export class OrderCancellationService extends SalesBaseService {
    async list(tenantSlug: string, filters: CancellationFilters = {}, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<CancellationListItem>> {
        return this.requestPaginated<CancellationListItem>({ url: SALES_API.orderCancellation(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async get(tenantSlug: string, cancellationId: string, options: SalesRequestOptions = {}): Promise<Cancellation> {
        return this.request<Cancellation>({ url: SALES_API.orderCancellationDetail(tenantSlug, cancellationId), method: "GET" }, options);
    }

    async requestCancellation(tenantSlug: string, payload: CancellationRequestPayload, options: SalesRequestOptions = {}): Promise<Cancellation> {
        return this.request<Cancellation>({ url: SALES_API.orderCancellation(tenantSlug), method: "POST", data: payload }, options);
    }

    async approve(tenantSlug: string, cancellationId: string, payload: CancellationApprovePayload = {}, options: SalesRequestOptions = {}): Promise<Cancellation> {
        return this.request<Cancellation>({ url: SALES_API.orderCancellationApprove(tenantSlug, cancellationId), method: "POST", data: payload }, options);
    }

    async reject(tenantSlug: string, cancellationId: string, payload: CancellationRejectPayload, options: SalesRequestOptions = {}): Promise<Cancellation> {
        return this.request<Cancellation>({ url: SALES_API.orderCancellationReject(tenantSlug, cancellationId), method: "POST", data: payload }, options);
    }

    async order(tenantSlug: string, cancellationId: string, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderCancellationOrder(tenantSlug, cancellationId), method: "GET" }, options);
    }
}

export const orderCancellationService = new OrderCancellationService();

export type { CancellationReason, CancellationStatus };