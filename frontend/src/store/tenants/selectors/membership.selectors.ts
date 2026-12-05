import type { RootState } from "../../types";
import type { TenantMembership, TenantRole } from "../../../types/tenants";

export const selectMembershipState = (state: RootState) => state.tenants.membership;

export const selectMembershipItems = (state: RootState): TenantMembership[] => selectMembershipState(state).items;

export const selectCurrentMembership = (state: RootState): TenantMembership | null => selectMembershipState(state).current;

export const selectMembershipStatus = (state: RootState) => selectMembershipState(state).status;

export const selectMembershipError = (state: RootState): string | null => selectMembershipState(state).error;

export const selectMembershipIsLoading = (state: RootState): boolean => selectMembershipState(state).status === "loading";

export const selectMembershipById = (state: RootState, membershipId: number): TenantMembership | undefined =>
    selectMembershipItems(state).find((membership) => membership.id === membershipId);

export const selectMembershipsByRole = (state: RootState, role: TenantRole): TenantMembership[] =>
    selectMembershipItems(state).filter((membership) => membership.role === role);

export const selectActiveMemberships = (state: RootState): TenantMembership[] =>
    selectMembershipItems(state).filter((membership) => membership.is_active);

export const selectMembershipCount = (state: RootState): number => selectMembershipItems(state).length;