// frontend/src/services/sales/order_approval.service.ts

import { SALES_API } from "@/constants/api/sales";
import type { SalesOrder, SalesOrderApprovalDecisionPayload } from "@/types/sales";
import { SalesBaseService, type SalesRequestOptions } from "./base.service";

export class OrderApprovalService extends SalesBaseService {
    async pending(tenantSlug: string, options: SalesRequestOptions = {}): Promise<SalesOrder[]> {
        return this.request<SalesOrder[]>({ url: SALES_API.orderApprovalPending(tenantSlug), method: "GET" }, options);
    }

    async submit(tenantSlug: string, orderId: string, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderApprovalSubmit(tenantSlug, orderId), method: "POST", data: {} }, options);
    }

    async approve(tenantSlug: string, orderId: string, payload: SalesOrderApprovalDecisionPayload = { action: "approve" }, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderApprovalApprove(tenantSlug, orderId), method: "POST", data: payload }, options);
    }

    async reject(tenantSlug: string, orderId: string, payload: SalesOrderApprovalDecisionPayload, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderApprovalReject(tenantSlug, orderId), method: "POST", data: payload }, options);
    }

    async escalate(tenantSlug: string, orderId: string, payload: SalesOrderApprovalDecisionPayload, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderApprovalEscalate(tenantSlug, orderId), method: "POST", data: payload }, options);
    }

    async withdraw(tenantSlug: string, orderId: string, payload: SalesOrderApprovalDecisionPayload, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderApprovalWithdraw(tenantSlug, orderId), method: "POST", data: payload }, options);
    }
}

export const orderApprovalService = new OrderApprovalService();