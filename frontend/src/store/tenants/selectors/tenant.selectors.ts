import type { RootState } from "../../store";
import type { Tenant } from "../../../types/tenants";

export const selectTenantState = (state: RootState) => state.tenants.tenant;

export const selectTenantItems = (state: RootState): Tenant[] => selectTenantState(state).items;

export const selectCurrentTenant = (state: RootState): Tenant | null => selectTenantState(state).current;

export const selectTenantStatus = (state: RootState) => selectTenantState(state).status;

export const selectTenantError = (state: RootState): string | null => selectTenantState(state).error;

export const selectTenantIsLoading = (state: RootState): boolean => selectTenantState(state).status === "loading";

export const selectTenantById = (state: RootState, tenantId: number): Tenant | undefined =>
    selectTenantItems(state).find((tenant) => tenant.id === tenantId);

export const selectTenantBySlug = (state: RootState, slug: string): Tenant | undefined =>
    selectTenantItems(state).find((tenant) => tenant.slug === slug);