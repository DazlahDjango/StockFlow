// frontend/src/services/catalog/productImage.service.ts

import { CATALOG_API } from "@/constants/api/catalog";
import type {
    ProductImage,
    ProductImageCreatePayload,
    ProductImageDetail,
    ProductImageFilters,
    ProductImageUpdatePayload,
} from "@/types/catalog";
import { CatalogBaseService, buildBaseServiceConfig, type RequestOptions } from "./base.service";

class ProductImageService extends CatalogBaseService<ProductImage, ProductImageCreatePayload, ProductImageUpdatePayload, ProductImageFilters> {
    constructor() {
        super(buildBaseServiceConfig((tenantSlug) => CATALOG_API.tenant.productImages(tenantSlug)));
    }

    async getDetail(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductImageDetail> {
        return this.request<ProductImageDetail>({ url: CATALOG_API.tenant.productImageDetail(tenantSlug, id), method: "GET" }, options);
    }

    async setPrimary(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<ProductImageDetail> {
        return this.request<ProductImageDetail>({ url: CATALOG_API.tenant.productImageSetPrimary(tenantSlug, id), method: "POST" }, options);
    }
}

export const productImageService = new ProductImageService();
export default productImageService;