// frontend/src/services/catalog/unitOfMeasure.service.ts

import { CATALOG_API } from "@/constants/api/catalog";
import type {
    UnitOfMeasure,
    UnitOfMeasureCreatePayload,
    UnitOfMeasureDetail,
    UnitOfMeasureFilters,
    UnitOfMeasureUpdatePayload,
} from "@/types/catalog";
import { CatalogBaseService, buildBaseServiceConfig, type RequestOptions } from "./base.service";

class UnitOfMeasureService extends CatalogBaseService<UnitOfMeasure, UnitOfMeasureCreatePayload, UnitOfMeasureUpdatePayload, UnitOfMeasureFilters> {
    constructor() {
        super(buildBaseServiceConfig((tenantSlug) => CATALOG_API.tenant.unitsOfMeasure(tenantSlug)));
    }

    async getDetail(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<UnitOfMeasureDetail> {
        return this.request<UnitOfMeasureDetail>({ url: CATALOG_API.tenant.unitOfMeasureDetail(tenantSlug, id), method: "GET" }, options);
    }

    async activate(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<UnitOfMeasureDetail> {
        return this.request<UnitOfMeasureDetail>({ url: CATALOG_API.tenant.unitOfMeasureActivate(tenantSlug, id), method: "POST" }, options);
    }

    async restore(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<UnitOfMeasureDetail> {
        return this.request<UnitOfMeasureDetail>({ url: CATALOG_API.tenant.unitOfMeasureRestore(tenantSlug, id), method: "POST" }, options);
    }
}

export const unitOfMeasureService = new UnitOfMeasureService();
export default unitOfMeasureService;