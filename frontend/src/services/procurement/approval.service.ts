import { PROCUREMENT_API } from "@/constants/api/procurement";
import type {
    Approval,
    ApprovalDecisionInput,
    ApprovalFilters,
    ApprovalListItem,
} from "@/types/procurement";
import { ProcurementBaseService, type ProcurementPaginatedResult, type ProcurementRequestOptions } from "./base.service";

const toQueryParams = (filters?: ApprovalFilters): Record<string, string | number | boolean> => {
    if (!filters) {
        return {};
    }
    const params: Record<string, string | number | boolean> = {};
    for (const [key, value] of Object.entries(filters)) {
        if (value === undefined || value === null || value === "") {
            continue;
        }
        if (Array.isArray(value)) {
            if (value.length === 0) {
                continue;
            }
            params[key] = value.join(",");
            continue;
        }
        params[key] = value as string | number | boolean;
    }
    return params;
};

class ApprovalService extends ProcurementBaseService {
    async list(tenantSlug: string, filters?: ApprovalFilters, options: ProcurementRequestOptions = {}): Promise<ProcurementPaginatedResult<ApprovalListItem>> {
        return this.requestPaginated<ApprovalListItem>({
            url: PROCUREMENT_API.approval.list(tenantSlug),
            method: "GET",
            params: toQueryParams(filters),
        }, options);
    }

    async get(tenantSlug: string, approvalId: number | string, options: ProcurementRequestOptions = {}): Promise<Approval> {
        return this.request<Approval>({
            url: PROCUREMENT_API.approval.detail(tenantSlug, approvalId),
            method: "GET",
        }, options);
    }

    async decide(tenantSlug: string, approvalId: number | string, payload: ApprovalDecisionInput, options: ProcurementRequestOptions = {}): Promise<Approval> {
        return this.request<Approval>({
            url: PROCUREMENT_API.approval.decide(tenantSlug, approvalId),
            method: "POST",
            data: payload,
        }, options);
    }
}

export const approvalService = new ApprovalService();