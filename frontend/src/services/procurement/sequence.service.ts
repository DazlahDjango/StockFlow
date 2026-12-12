import { PROCUREMENT_API } from "@/constants/api/procurement";
import type {
    Sequence,
    SequenceFilters,
    SequenceInput,
    SequenceUpdateInput,
} from "@/types/procurement";
import { ProcurementBaseService, type ProcurementPaginatedResult, type ProcurementRequestOptions } from "./base.service";

const toQueryParams = (filters?: SequenceFilters): Record<string, string | number | boolean> => {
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

class SequenceService extends ProcurementBaseService {
    async list(tenantSlug: string, filters?: SequenceFilters, options: ProcurementRequestOptions = {}): Promise<ProcurementPaginatedResult<Sequence>> {
        return this.requestPaginated<Sequence>({
            url: PROCUREMENT_API.sequence.list(tenantSlug),
            method: "GET",
            params: toQueryParams(filters),
        }, options);
    }

    async get(tenantSlug: string, sequenceId: number | string, options: ProcurementRequestOptions = {}): Promise<Sequence> {
        return this.request<Sequence>({
            url: PROCUREMENT_API.sequence.detail(tenantSlug, sequenceId),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, payload: SequenceInput, options: ProcurementRequestOptions = {}): Promise<Sequence> {
        return this.request<Sequence>({
            url: PROCUREMENT_API.sequence.list(tenantSlug),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, sequenceId: number | string, payload: SequenceUpdateInput, options: ProcurementRequestOptions = {}): Promise<Sequence> {
        return this.request<Sequence>({
            url: PROCUREMENT_API.sequence.detail(tenantSlug, sequenceId),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, sequenceId: number | string, options: ProcurementRequestOptions = {}): Promise<void> {
        return this.requestVoid({
            url: PROCUREMENT_API.sequence.detail(tenantSlug, sequenceId),
            method: "DELETE",
        }, options);
    }

    async reset(tenantSlug: string, sequenceId: number | string, options: ProcurementRequestOptions = {}): Promise<Sequence> {
        return this.request<Sequence>({
            url: PROCUREMENT_API.sequence.reset(tenantSlug, sequenceId),
            method: "POST",
        }, options);
    }
}

export const sequenceService = new SequenceService();