// frontend/src/services/suppliers/category.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type { SupplierCategory, SupplierCategoryListItem, SupplierCategoryTreeNode, SupplierCategoryCreatePayload, SupplierCategoryUpdatePayload, SupplierCategoryMovePayload } from "@/types/suppliers";

export class CategoryService extends BaseService {
    async list(tenantSlug: string, options?: RequestOptions): Promise<SupplierCategoryListItem[]> {
        return this.request<SupplierCategoryListItem[]>({
            url: SUPPLIERS_API.category.list(tenantSlug),
            method: "GET",
        }, options);
    }

    async getTree(tenantSlug: string, options?: RequestOptions): Promise<SupplierCategoryTreeNode[]> {
        return this.request<SupplierCategoryTreeNode[]>({
            url: SUPPLIERS_API.category.tree(tenantSlug),
            method: "GET",
        }, options);
    }

    async get(tenantSlug: string, id: number, options?: RequestOptions): Promise<SupplierCategory> {
        return this.request<SupplierCategory>({
            url: SUPPLIERS_API.category.detail(tenantSlug, id),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, payload: SupplierCategoryCreatePayload, options?: RequestOptions): Promise<SupplierCategory> {
        return this.request<SupplierCategory>({
            url: SUPPLIERS_API.category.create(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, id: number, payload: SupplierCategoryUpdatePayload, options?: RequestOptions): Promise<SupplierCategory> {
        return this.request<SupplierCategory>({
            url: SUPPLIERS_API.category.update(tenantSlug, id),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, id: number, options?: RequestOptions): Promise<void> {
        return this.requestVoid({
            url: SUPPLIERS_API.category.delete(tenantSlug, id),
            method: "DELETE",
        }, options);
    }

    async restore(tenantSlug: string, id: number, options?: RequestOptions): Promise<SupplierCategory> {
        return this.request<SupplierCategory>({
            url: SUPPLIERS_API.category.restore(tenantSlug, id),
            method: "POST",
        }, options);
    }

    async move(tenantSlug: string, id: number, payload: SupplierCategoryMovePayload, options?: RequestOptions): Promise<SupplierCategory> {
        return this.request<SupplierCategory>({
            url: SUPPLIERS_API.category.move(tenantSlug, id),
            method: "POST",
            data: payload,
        }, options);
    }
}

export const categoryService = new CategoryService();