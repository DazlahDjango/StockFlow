// frontend/src/services/suppliers/note.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type { SupplierNote, SupplierNoteListItem, SupplierNoteCreatePayload, SupplierNoteUpdatePayload, SupplierNoteVisibilityPayload } from "@/types/suppliers";

export class NoteService extends BaseService {
    async list(tenantSlug: string, supplierId: number, options?: RequestOptions): Promise<SupplierNoteListItem[]> {
        return this.request<SupplierNoteListItem[]>({
            url: SUPPLIERS_API.note.list(tenantSlug, supplierId),
            method: "GET",
        }, options);
    }

    async get(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierNote> {
        return this.request<SupplierNote>({
            url: SUPPLIERS_API.note.detail(tenantSlug, supplierId, id),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, supplierId: number, payload: SupplierNoteCreatePayload, options?: RequestOptions): Promise<SupplierNote> {
        return this.request<SupplierNote>({
            url: SUPPLIERS_API.note.create(tenantSlug, supplierId),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, supplierId: number, id: number, payload: SupplierNoteUpdatePayload, options?: RequestOptions): Promise<SupplierNote> {
        return this.request<SupplierNote>({
            url: SUPPLIERS_API.note.update(tenantSlug, supplierId, id),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<void> {
        return this.requestVoid({
            url: SUPPLIERS_API.note.delete(tenantSlug, supplierId, id),
            method: "DELETE",
        }, options);
    }

    async restore(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierNote> {
        return this.request<SupplierNote>({
            url: SUPPLIERS_API.note.restore(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async pin(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierNote> {
        return this.request<SupplierNote>({
            url: SUPPLIERS_API.note.pin(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async unpin(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierNote> {
        return this.request<SupplierNote>({
            url: SUPPLIERS_API.note.unpin(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async changeVisibility(tenantSlug: string, supplierId: number, id: number, payload: SupplierNoteVisibilityPayload, options?: RequestOptions): Promise<SupplierNote> {
        return this.request<SupplierNote>({
            url: SUPPLIERS_API.note.visibility(tenantSlug, supplierId, id),
            method: "POST",
            data: payload,
        }, options);
    }
}

export const noteService = new NoteService();