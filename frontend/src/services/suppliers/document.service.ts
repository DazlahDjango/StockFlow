// frontend/src/services/suppliers/document.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type {
    SupplierDocument, SupplierDocumentListItem, SupplierDocumentCreatePayload, SupplierDocumentUpdatePayload,
    SupplierDocumentReplacePayload, SupplierDocumentRejectPayload, SupplierDocumentDownloadResponse
} from "@/types/suppliers";

export class DocumentService extends BaseService {
    async list(tenantSlug: string, supplierId: number, options?: RequestOptions): Promise<SupplierDocumentListItem[]> {
        return this.request<SupplierDocumentListItem[]>({
            url: SUPPLIERS_API.document.list(tenantSlug, supplierId),
            method: "GET",
        }, options);
    }

    async get(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierDocument> {
        return this.request<SupplierDocument>({
            url: SUPPLIERS_API.document.detail(tenantSlug, supplierId, id),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, supplierId: number, payload: SupplierDocumentCreatePayload, options?: RequestOptions): Promise<SupplierDocument> {
        const formData = new FormData();
        Object.entries(payload).forEach(([key, value]) => {
            if (value !== undefined && value !== null) {
                if (value instanceof File) formData.append(key, value);
                else if (typeof value === "object") formData.append(key, JSON.stringify(value));
                else formData.append(key, String(value));
            }
        });
        return this.request<SupplierDocument>({
            url: SUPPLIERS_API.document.create(tenantSlug, supplierId),
            method: "POST",
            data: formData,
            headers: { "Content-Type": "multipart/form-data" },
        }, options);
    }

    async update(tenantSlug: string, supplierId: number, id: number, payload: SupplierDocumentUpdatePayload, options?: RequestOptions): Promise<SupplierDocument> {
        return this.request<SupplierDocument>({
            url: SUPPLIERS_API.document.update(tenantSlug, supplierId, id),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<void> {
        return this.requestVoid({
            url: SUPPLIERS_API.document.delete(tenantSlug, supplierId, id),
            method: "DELETE",
        }, options);
    }

    async restore(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierDocument> {
        return this.request<SupplierDocument>({
            url: SUPPLIERS_API.document.restore(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async replace(tenantSlug: string, supplierId: number, id: number, payload: SupplierDocumentReplacePayload, options?: RequestOptions): Promise<SupplierDocument> {
        const formData = new FormData();
        Object.entries(payload).forEach(([key, value]) => {
            if (value !== undefined && value !== null) {
                if (value instanceof File) formData.append(key, value);
                else formData.append(key, String(value));
            }
        });
        return this.request<SupplierDocument>({
            url: SUPPLIERS_API.document.replace(tenantSlug, supplierId, id),
            method: "POST",
            data: formData,
            headers: { "Content-Type": "multipart/form-data" },
        }, options);
    }

    async approve(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierDocument> {
        return this.request<SupplierDocument>({
            url: SUPPLIERS_API.document.approve(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async reject(tenantSlug: string, supplierId: number, id: number, payload: SupplierDocumentRejectPayload, options?: RequestOptions): Promise<SupplierDocument> {
        return this.request<SupplierDocument>({
            url: SUPPLIERS_API.document.reject(tenantSlug, supplierId, id),
            method: "POST",
            data: payload,
        }, options);
    }

    async expire(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierDocument> {
        return this.request<SupplierDocument>({
            url: SUPPLIERS_API.document.expire(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async verify(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierDocument> {
        return this.request<SupplierDocument>({
            url: SUPPLIERS_API.document.verify(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async download(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierDocumentDownloadResponse> {
        return this.request<SupplierDocumentDownloadResponse>({
            url: SUPPLIERS_API.document.download(tenantSlug, supplierId, id),
            method: "GET",
        }, options);
    }
}

export const documentService = new DocumentService();