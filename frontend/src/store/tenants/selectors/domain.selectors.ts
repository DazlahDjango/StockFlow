import type { RootState } from "../../types";
import type { TenantDomain, TenantDomainStatus } from "../../../types/tenants";

export const selectDomainState = (state: RootState) => state.tenants.domain;

export const selectDomainItems = (state: RootState): TenantDomain[] => selectDomainState(state).items;

export const selectDomainStatus = (state: RootState) => selectDomainState(state).status;

export const selectDomainError = (state: RootState): string | null => selectDomainState(state).error;

export const selectDomainIsLoading = (state: RootState): boolean => selectDomainState(state).status === "loading";

export const selectDomainById = (state: RootState, domainId: number): TenantDomain | undefined =>
    selectDomainItems(state).find((domain) => domain.id === domainId);

export const selectDomainsByStatus = (state: RootState, status: TenantDomainStatus): TenantDomain[] =>
    selectDomainItems(state).filter((domain) => domain.status === status);

export const selectPrimaryDomain = (state: RootState): TenantDomain | undefined =>
    selectDomainItems(state).find((domain) => domain.is_primary);

export const selectDomainCount = (state: RootState): number => selectDomainItems(state).length;