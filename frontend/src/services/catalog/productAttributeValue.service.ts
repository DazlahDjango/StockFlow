// frontend/src/services/catalog/productAttributeValue.service.ts

import { CATALOG_API } from "@/constants/api/catalog";
import type {
    ProductAttributeValue,
    ProductAttributeValueCreatePayload,
    ProductAttributeValueDetail,
    ProductAttributeValueFilters,
    ProductAttributeValueUpdatePayload,
} from "@/types/catalog";
import { CatalogBaseService, buildBaseServiceConfig, type RequestOptions } from "./base.service";

class ProductAttributeValueService extends CatalogBaseService<ProductAttributeValue, ProductAttributeValueCreatePayload, ProductAttributeValueUpdatePayload, ProductAttributeValueFilters> {
    constructor() {
        super(buildBaseServiceConfig((tenantSlug) => CATALOG_API.tenant.productAttributeValues(tenantSlug)));
    }

    async getDetail(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductAttributeValueDetail> {
        return this.request<ProductAttributeValueDetail>({ url: CATALOG_API.tenant.productAttributeValueDetail(tenantSlug, id), method: "GET" }, options);
    }
}

export const productAttributeValueService = new ProductAttributeValueService();
export default productAttributeValueService;