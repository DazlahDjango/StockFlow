import { useCallback, useMemo } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    changeMemberRoleThunk,
    clearCurrentMember,
    clearMembershipError,
    fetchMember,
    fetchMembers,
    inviteMemberThunk,
    reactivateMemberThunk,
    removeMemberThunk,
    suspendMemberThunk,
} from "@/store/tenants";
import {
    selectActiveMemberships,
    selectCurrentMembership,
    selectMembershipCount,
    selectMembershipError,
    selectMembershipIsLoading,
    selectMembershipItems,
    selectMembershipStatus,
} from "@/store/tenants/selectors";
import type { ChangeMemberRoleDto, InviteMemberDto, TenantRole } from "@/types/tenants";

export const useMemberships = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectMembershipItems);
    const current = useAppSelector(selectCurrentMembership);
    const active = useAppSelector(selectActiveMemberships);
    const count = useAppSelector(selectMembershipCount);
    const status = useAppSelector(selectMembershipStatus);
    const error = useAppSelector(selectMembershipError);
    const isLoading = useAppSelector(selectMembershipIsLoading);

    const list = useCallback((slug: string) => dispatch(fetchMembers(slug)).unwrap(), [dispatch]);
    const load = useCallback(
        (slug: string, membershipId: number) => dispatch(fetchMember({ slug, membershipId })).unwrap(),
        [dispatch],
    );
    const invite = useCallback(
        (slug: string, payload: InviteMemberDto) => dispatch(inviteMemberThunk({ slug, payload })).unwrap(),
        [dispatch],
    );
    const changeRole = useCallback(
        (slug: string, membershipId: number, payload: ChangeMemberRoleDto) =>
            dispatch(changeMemberRoleThunk({ slug, membershipId, payload })).unwrap(),
        [dispatch],
    );
    const suspend = useCallback((slug: string, membershipId: number) => dispatch(suspendMemberThunk({ slug, membershipId })).unwrap(), [dispatch]);
    const reactivate = useCallback(
        (slug: string, membershipId: number) => dispatch(reactivateMemberThunk({ slug, membershipId })).unwrap(),
        [dispatch],
    );
    const remove = useCallback((slug: string, membershipId: number) => dispatch(removeMemberThunk({ slug, membershipId })).unwrap(), [dispatch]);
    const byId = useCallback((membershipId: number) => items.find((entry) => entry.id === membershipId), [items]);
    const byRole = useCallback((role: TenantRole) => items.filter((entry) => entry.role === role), [items]);
    const clearCurrent = useCallback(() => dispatch(clearCurrentMember()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearMembershipError()), [dispatch]);
    const selectors = useMemo(() => ({ byId, byRole }), [byId, byRole]);
    const actions = useMemo(
        () => ({ list, load, invite, changeRole, suspend, reactivate, remove, clearCurrent, clearError }),
        [list, load, invite, changeRole, suspend, reactivate, remove, clearCurrent, clearError],
    );

    return {
        data: { items, current, active, count },
        selectors,
        status,
        error,
        isLoading,
        actions,
    };
};