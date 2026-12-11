// frontend/src/services/sales/fulfilment.service.ts

import { SALES_API } from "@/constants/api/sales";
import type {
    Fulfilment,
    FulfilmentCancelPayload,
    FulfilmentCreatePayload,
    FulfilmentFailPayload,
    FulfilmentFilters,
    FulfilmentListItem,
    FulfilmentPackCompletePayload,
    FulfilmentPackRecordPayload,
    FulfilmentPickCancelPayload,
    FulfilmentPickCompletePayload,
    FulfilmentPickRecordPayload,
    FulfilmentPickStartPayload,
    FulfilmentReversePayload,
    FulfilmentStatus,
} from "@/types/sales";
import { buildSalesQuery, SalesBaseService, type SalesPaginatedResult, type SalesRequestOptions } from "./base.service";

export class FulfilmentService extends SalesBaseService {
    async list(tenantSlug: string, filters: FulfilmentFilters = {}, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<FulfilmentListItem>> {
        return this.requestPaginated<FulfilmentListItem>({ url: SALES_API.fulfilments(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async get(tenantSlug: string, fulfilmentId: string, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentDetail(tenantSlug, fulfilmentId), method: "GET" }, options);
    }

    async create(tenantSlug: string, payload: FulfilmentCreatePayload, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilments(tenantSlug), method: "POST", data: payload }, options);
    }

    async startPicking(tenantSlug: string, fulfilmentId: string, payload: FulfilmentPickStartPayload = {}, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentPickStart(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async recordPick(tenantSlug: string, fulfilmentId: string, payload: FulfilmentPickRecordPayload, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentPickRecord(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async completePicking(tenantSlug: string, fulfilmentId: string, payload: FulfilmentPickCompletePayload = {}, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentPickComplete(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async cancelPicking(tenantSlug: string, fulfilmentId: string, payload: FulfilmentPickCancelPayload, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentPickCancel(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async startPacking(tenantSlug: string, fulfilmentId: string, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentPackStart(tenantSlug, fulfilmentId), method: "POST", data: {} }, options);
    }

    async recordPack(tenantSlug: string, fulfilmentId: string, payload: FulfilmentPackRecordPayload, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentPackRecord(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async completePacking(tenantSlug: string, fulfilmentId: string, payload: FulfilmentPackCompletePayload = {}, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentPackComplete(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async markReadyForDispatch(tenantSlug: string, fulfilmentId: string, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentPackReady(tenantSlug, fulfilmentId), method: "POST", data: {} }, options);
    }

    async failPacking(tenantSlug: string, fulfilmentId: string, payload: FulfilmentFailPayload, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentPackFail(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async cancel(tenantSlug: string, fulfilmentId: string, payload: FulfilmentCancelPayload, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentCancel(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async fail(tenantSlug: string, fulfilmentId: string, payload: FulfilmentFailPayload, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentFail(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async reverse(tenantSlug: string, fulfilmentId: string, payload: FulfilmentReversePayload, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentReverse(tenantSlug, fulfilmentId), method: "POST", data: payload }, options);
    }

    async reopen(tenantSlug: string, fulfilmentId: string, options: SalesRequestOptions = {}): Promise<Fulfilment> {
        return this.request<Fulfilment>({ url: SALES_API.fulfilmentReopen(tenantSlug, fulfilmentId), method: "POST", data: {} }, options);
    }
}

export const fulfilmentService = new FulfilmentService();

export type { FulfilmentStatus };