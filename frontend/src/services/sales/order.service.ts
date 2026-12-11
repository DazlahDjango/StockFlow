// frontend/src/services/sales/order.service.ts

import { SALES_API } from "@/constants/api/sales";
import type {
    SalesOrder,
    SalesOrderAllowedTransitions,
    SalesOrderCancelPayload,
    SalesOrderConfirmPayload,
    SalesOrderCreatePayload,
    SalesOrderExportResponse,
    SalesOrderFilters,
    SalesOrderHoldPayload,
    SalesOrderLine,
    SalesOrderLineCreatePayload,
    SalesOrderLineListItem,
    SalesOrderLineReorderPayload,
    SalesOrderLineUpdatePayload,
    SalesOrderListItem,
    SalesOrderPendingAvailabilityRow,
    SalesOrderUpdatePayload,
} from "@/types/sales";
import { buildSalesQuery, SalesBaseService, type SalesPaginatedResult, type SalesRequestOptions } from "./base.service";

export class OrderService extends SalesBaseService {
    async list(tenantSlug: string, filters: SalesOrderFilters = {}, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<SalesOrderListItem>> {
        return this.requestPaginated<SalesOrderListItem>({ url: SALES_API.orders(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async get(tenantSlug: string, orderId: string, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderDetail(tenantSlug, orderId), method: "GET" }, options);
    }

    async create(tenantSlug: string, payload: SalesOrderCreatePayload, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        const headers = payload.idempotency_key ? { "Idempotency-Key": payload.idempotency_key } : undefined;
        return this.request<SalesOrder>({ url: SALES_API.orders(tenantSlug), method: "POST", data: payload, headers }, { ...options, headers: { ...(options.headers ?? {}), ...(headers ?? {}) } });
    }

    async update(tenantSlug: string, orderId: string, payload: SalesOrderUpdatePayload, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderDetail(tenantSlug, orderId), method: "PATCH", data: payload }, options);
    }

    async remove(tenantSlug: string, orderId: string, payload: SalesOrderCancelPayload, options: SalesRequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: SALES_API.orderDetail(tenantSlug, orderId), method: "DELETE", data: payload }, options);
    }

    async confirm(tenantSlug: string, orderId: string, payload: SalesOrderConfirmPayload = {}, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderConfirm(tenantSlug, orderId), method: "POST", data: payload }, options);
    }

    async hold(tenantSlug: string, orderId: string, payload: SalesOrderHoldPayload = {}, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderHold(tenantSlug, orderId), method: "POST", data: payload }, options);
    }

    async release(tenantSlug: string, orderId: string, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderRelease(tenantSlug, orderId), method: "POST", data: {} }, options);
    }

    async cancel(tenantSlug: string, orderId: string, payload: SalesOrderCancelPayload, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderCancel(tenantSlug, orderId), method: "POST", data: payload }, options);
    }

    async pendingAvailability(tenantSlug: string, orderId: string, options: SalesRequestOptions = {}): Promise<SalesOrderPendingAvailabilityRow[]> {
        return this.request<SalesOrderPendingAvailabilityRow[]>({ url: SALES_API.orderPendingAvailability(tenantSlug, orderId), method: "GET" }, options);
    }

    async allowedTransitions(tenantSlug: string, orderId: string, options: SalesRequestOptions = {}): Promise<SalesOrderAllowedTransitions> {
        return this.request<SalesOrderAllowedTransitions>({ url: SALES_API.orderAllowedTransitions(tenantSlug, orderId), method: "GET" }, options);
    }

    async export(tenantSlug: string, filters: SalesOrderFilters = {}, options: SalesRequestOptions = {}): Promise<SalesOrderExportResponse> {
        return this.request<SalesOrderExportResponse>({ url: SALES_API.orderExport(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async listLines(tenantSlug: string, orderId: string, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<SalesOrderLineListItem>> {
        return this.requestPaginated<SalesOrderLineListItem>({ url: SALES_API.orderLines(tenantSlug), method: "GET", params: { order_id: orderId } }, options);
    }

    async getLine(tenantSlug: string, lineId: string, options: SalesRequestOptions = {}): Promise<SalesOrderLine> {
        return this.request<SalesOrderLine>({ url: SALES_API.orderLineDetail(tenantSlug, lineId), method: "GET" }, options);
    }

    async createLine(tenantSlug: string, orderId: string, payload: SalesOrderLineCreatePayload, options: SalesRequestOptions = {}): Promise<SalesOrderLine> {
        return this.request<SalesOrderLine>({ url: SALES_API.orderLines(tenantSlug), method: "POST", data: { order_id: orderId, ...payload } }, options);
    }

    async updateLine(tenantSlug: string, lineId: string, payload: SalesOrderLineUpdatePayload, options: SalesRequestOptions = {}): Promise<SalesOrderLine> {
        return this.request<SalesOrderLine>({ url: SALES_API.orderLineDetail(tenantSlug, lineId), method: "PATCH", data: payload }, options);
    }

    async removeLine(tenantSlug: string, lineId: string, options: SalesRequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: SALES_API.orderLineDetail(tenantSlug, lineId), method: "DELETE" }, options);
    }

    async reorderLines(tenantSlug: string, payload: SalesOrderLineReorderPayload, options: SalesRequestOptions = {}): Promise<SalesOrderLineListItem[]> {
        return this.request<SalesOrderLineListItem[]>({ url: SALES_API.orderLinesReorder(tenantSlug), method: "POST", data: payload }, options);
    }
}

export const orderService = new OrderService();