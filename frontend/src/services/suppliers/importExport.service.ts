// frontend/src/services/suppliers/importExport.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type { SupplierExportRequest, SupplierExportResponse, SupplierImportRequest, SupplierImportResponse } from "@/types/suppliers";

export class ImportExportService extends BaseService {
    async exportSuppliers(tenantSlug: string, payload: SupplierExportRequest, options?: RequestOptions): Promise<SupplierExportResponse> {
        return this.request<SupplierExportResponse>({
            url: SUPPLIERS_API.importExport.export(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }

    async importSuppliers(tenantSlug: string, payload: SupplierImportRequest, options?: RequestOptions): Promise<SupplierImportResponse> {
        if (payload.file) {
            const formData = new FormData();
            formData.append("file", payload.file);
            if (payload.format) formData.append("format", payload.format);
            return this.request<SupplierImportResponse>({
                url: SUPPLIERS_API.importExport.import(tenantSlug),
                method: "POST",
                data: formData,
                headers: { "Content-Type": "multipart/form-data" },
            }, options);
        }
        return this.request<SupplierImportResponse>({
            url: SUPPLIERS_API.importExport.import(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }
}

export const importExportService = new ImportExportService();