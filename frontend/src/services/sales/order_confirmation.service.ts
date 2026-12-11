// frontend/src/services/sales/order_confirmation.service.ts

import { SALES_API } from "@/constants/api/sales";
import type { SalesOrder, SalesOrderConfirmPayload } from "@/types/sales";
import { SalesBaseService, type SalesRequestOptions } from "./base.service";

export class OrderConfirmationService extends SalesBaseService {
    async confirm(tenantSlug: string, orderId: string, payload: SalesOrderConfirmPayload = {}, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderConfirmationConfirm(tenantSlug, orderId), method: "POST", data: payload }, options);
    }

    async readiness(tenantSlug: string, orderId: string, options: SalesRequestOptions = {}): Promise<{ ready: boolean }> {
        return this.request<{ ready: boolean }>({ url: SALES_API.orderConfirmationReadiness(tenantSlug, orderId), method: "GET" }, options);
    }

    async autoConfirm(tenantSlug: string, orderId: string, options: SalesRequestOptions = {}): Promise<SalesOrder> {
        return this.request<SalesOrder>({ url: SALES_API.orderConfirmationAutoConfirm(tenantSlug, orderId), method: "POST", data: {} }, options);
    }
}

export const orderConfirmationService = new OrderConfirmationService();