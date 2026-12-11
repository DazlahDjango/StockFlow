// frontend/src/services/sales/sales_note.service.ts

import { SALES_API } from "@/constants/api/sales";
import type { SalesNote, SalesNoteCreatePayload, SalesNoteFilters, SalesNoteListItem, SalesNoteUpdatePayload } from "@/types/sales";
import { buildSalesQuery, SalesBaseService, type SalesPaginatedResult, type SalesRequestOptions } from "./base.service";

export class SalesNoteService extends SalesBaseService {
    async list(tenantSlug: string, filters: SalesNoteFilters = {}, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<SalesNoteListItem>> {
        return this.requestPaginated<SalesNoteListItem>({ url: SALES_API.notes(tenantSlug), method: "GET", params: buildSalesQuery(filters) }, options);
    }

    async get(tenantSlug: string, noteId: string, options: SalesRequestOptions = {}): Promise<SalesNote> {
        return this.request<SalesNote>({ url: SALES_API.noteDetail(tenantSlug, noteId), method: "GET" }, options);
    }

    async create(tenantSlug: string, payload: SalesNoteCreatePayload, options: SalesRequestOptions = {}): Promise<SalesNote> {
        return this.request<SalesNote>({ url: SALES_API.notes(tenantSlug), method: "POST", data: payload }, options);
    }

    async update(tenantSlug: string, noteId: string, payload: SalesNoteUpdatePayload, options: SalesRequestOptions = {}): Promise<SalesNote> {
        return this.request<SalesNote>({ url: SALES_API.noteDetail(tenantSlug, noteId), method: "PATCH", data: payload }, options);
    }

    async remove(tenantSlug: string, noteId: string, options: SalesRequestOptions = {}): Promise<void> {
        return this.requestVoid({ url: SALES_API.noteDetail(tenantSlug, noteId), method: "DELETE" }, options);
    }

    async pin(tenantSlug: string, noteId: string, options: SalesRequestOptions = {}): Promise<SalesNote> {
        return this.request<SalesNote>({ url: SALES_API.notePin(tenantSlug, noteId), method: "POST", data: {} }, options);
    }

    async unpin(tenantSlug: string, noteId: string, options: SalesRequestOptions = {}): Promise<SalesNote> {
        return this.request<SalesNote>({ url: SALES_API.noteUnpin(tenantSlug, noteId), method: "POST", data: {} }, options);
    }
}

export const salesNoteService = new SalesNoteService();