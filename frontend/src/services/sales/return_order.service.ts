// frontend/src/services/sales/return_order.service.ts

import { SALES_API } from "@/constants/api/sales";
import type {
    ReturnDisposition,
    ReturnOrder,
    ReturnOrderBulkDispositionPayload,
    ReturnOrderCancelPayload,
    ReturnOrderCompleteInspectionPayload,
    ReturnOrderCreatePayload,
    ReturnOrderDecisionPayload,
    ReturnOrderFilters,
    ReturnOrderLine,
    ReturnOrderLineDispositionPayload,
    ReturnOrderLineReceivedPayload,
    ReturnOrderListItem,
    ReturnOrderReceivePayload,
    ReturnOrderReversePayload,
    ReturnOrderUpdateLinesPayload,
    ReturnOrderWriteOffPayload,
    ReturnReason,
    ReturnReasonListResponse,
    ReturnStatus,
} from "@/types/sales";
import { buildSalesQuery, SalesBaseService, type SalesPaginatedResult, type SalesRequestOptions } from "./base.service";

export class ReturnOrderService extends SalesBaseService {
    async list(tenantSlug: string, filters: ReturnOrderFilters = {}, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<ReturnOrderListItem>> {
        return this.requestPaginated<ReturnOrderListItem>({ url: SALES_API.returns(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async get(tenantSlug: string, returnId: string, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnDetail(tenantSlug, returnId), method: "GET" }, options);
    }

    async create(tenantSlug: string, payload: ReturnOrderCreatePayload, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returns(tenantSlug), method: "POST", data: payload }, options);
    }

    async updateLines(tenantSlug: string, returnId: string, payload: ReturnOrderUpdateLinesPayload, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnUpdateLines(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async submit(tenantSlug: string, returnId: string, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnSubmit(tenantSlug, returnId), method: "POST", data: {} }, options);
    }

    async approve(tenantSlug: string, returnId: string, payload: ReturnOrderDecisionPayload = { action: "approve" }, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnApprove(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async reject(tenantSlug: string, returnId: string, payload: ReturnOrderDecisionPayload, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnReject(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async receive(tenantSlug: string, returnId: string, payload: ReturnOrderReceivePayload = {}, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnReceive(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async recordLineReceived(tenantSlug: string, returnId: string, payload: ReturnOrderLineReceivedPayload, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnLineReceived(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async completeInspection(tenantSlug: string, returnId: string, payload: ReturnOrderCompleteInspectionPayload = {}, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnCompleteInspection(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async setLineDisposition(tenantSlug: string, returnId: string, payload: ReturnOrderLineDispositionPayload, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnLineDisposition(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async setBulkDisposition(tenantSlug: string, returnId: string, payload: ReturnOrderBulkDispositionPayload, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnBulkDisposition(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async restock(tenantSlug: string, returnId: string, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnRestock(tenantSlug, returnId), method: "POST", data: {} }, options);
    }

    async writeOff(tenantSlug: string, returnId: string, payload: ReturnOrderWriteOffPayload = {}, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnWriteOff(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async cancel(tenantSlug: string, returnId: string, payload: ReturnOrderCancelPayload, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnCancel(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async reverse(tenantSlug: string, returnId: string, payload: ReturnOrderReversePayload, options: SalesRequestOptions = {}): Promise<ReturnOrder> {
        return this.request<ReturnOrder>({ url: SALES_API.returnReverse(tenantSlug, returnId), method: "POST", data: payload }, options);
    }

    async reasons(tenantSlug: string, options: SalesRequestOptions = {}): Promise<ReturnReasonListResponse> {
        return this.request<ReturnReasonListResponse>({ url: SALES_API.returnReasons(tenantSlug), method: "GET" }, options);
    }
}

export const returnOrderService = new ReturnOrderService();

export type { ReturnDisposition, ReturnReason, ReturnStatus, ReturnOrderLine };