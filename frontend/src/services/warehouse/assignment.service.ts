import type { Assignment, AssignmentCreatePayload, AssignmentBulkAssignPayload, AssignmentUpdateRolePayload } from "@/types/warehouse";
import { WAREHOUSE_API } from "@/constants/api/warehouse";
import { BaseService, type RequestOptions, type PaginatedResult } from "./base.service";

export interface AssignmentListParams {
    page?: number;
    page_size?: number;
    user?: number | string;
    role?: string;
    status?: string;
}

export class AssignmentService extends BaseService {
    async list(slug: string, warehouseId: number | string, params?: AssignmentListParams, options: RequestOptions = {}): Promise<PaginatedResult<Assignment>> {
        return this.requestPaginated<Assignment>({ url: WAREHOUSE_API.assignment.list(slug, warehouseId), params, method: "GET" }, options);
    }

    async get(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<Assignment> {
        return this.request<Assignment>({ url: WAREHOUSE_API.assignment.detail(slug, warehouseId, id), method: "GET" }, options);
    }

    async create(slug: string, warehouseId: number | string, payload: AssignmentCreatePayload, options: RequestOptions = {}): Promise<Assignment> {
        return this.request<Assignment>({ url: WAREHOUSE_API.assignment.list(slug, warehouseId), method: "POST", data: payload }, options);
    }

    async bulkAssign(slug: string, warehouseId: number | string, payload: AssignmentBulkAssignPayload, options: RequestOptions = {}): Promise<{ created: Assignment[]; count: number }> {
        return this.request<{ created: Assignment[]; count: number }>({ url: WAREHOUSE_API.assignment.bulkAssign(slug, warehouseId), method: "POST", data: payload }, options);
    }

    async updateRole(slug: string, warehouseId: number | string, id: number | string, payload: AssignmentUpdateRolePayload, options: RequestOptions = {}): Promise<Assignment> {
        return this.request<Assignment>({ url: WAREHOUSE_API.assignment.updateRole(slug, warehouseId, id), method: "POST", data: payload }, options);
    }

    async setPrimary(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<Assignment> {
        return this.request<Assignment>({ url: WAREHOUSE_API.assignment.setPrimary(slug, warehouseId, id), method: "POST" }, options);
    }

    async suspend(slug: string, warehouseId: number | string, id: number | string, reason = "", options: RequestOptions = {}): Promise<Assignment> {
        return this.request<Assignment>({ url: WAREHOUSE_API.assignment.suspend(slug, warehouseId, id), method: "POST", data: { reason } }, options);
    }

    async resume(slug: string, warehouseId: number | string, id: number | string, options: RequestOptions = {}): Promise<Assignment> {
        return this.request<Assignment>({ url: WAREHOUSE_API.assignment.resume(slug, warehouseId, id), method: "POST" }, options);
    }

    async revoke(slug: string, warehouseId: number | string, id: number | string, reason = "", options: RequestOptions = {}): Promise<Assignment> {
        return this.request<Assignment>({ url: WAREHOUSE_API.assignment.revoke(slug, warehouseId, id), method: "POST", data: { reason } }, options);
    }
}

export const assignmentService = new AssignmentService();
export default assignmentService;