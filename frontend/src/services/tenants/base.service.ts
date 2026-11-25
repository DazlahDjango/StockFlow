import { type AxiosRequestConfig, type AxiosResponse } from "axios";
import { tenantsApiClient } from "../config";
import { tenantScopedBase } from "../../constants/api/tenants";

export type ApiEnvelope<T> = { data: T };

export const unwrap = <T>(response: AxiosResponse<ApiEnvelope<T>>): T => response.data.data;

export const tenantRequest = async <T>(config: AxiosRequestConfig): Promise<T> => {
    const response = await tenantsApiClient.request<ApiEnvelope<T>>(config);
    return unwrap(response);
};

export const scopedPath = (slug: string, path: string): string => `${tenantScopedBase(slug)}${path}`;