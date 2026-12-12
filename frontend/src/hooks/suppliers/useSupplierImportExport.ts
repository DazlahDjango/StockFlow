// frontend/src/hooks/suppliers/useSupplierImportExport.ts

import { useCallback } from "react";
import { importExportService } from "@/services/suppliers";
import type { SupplierExportRequest, SupplierImportRequest } from "@/types/suppliers";

export const useSupplierImportExport = (tenantSlug: string) => {
    const exportSuppliers = useCallback((payload: SupplierExportRequest) => {
        return importExportService.exportSuppliers(tenantSlug, payload);
    }, [tenantSlug]);

    const importSuppliers = useCallback((payload: SupplierImportRequest) => {
        return importExportService.importSuppliers(tenantSlug, payload);
    }, [tenantSlug]);

    return { exportSuppliers, importSuppliers };
};