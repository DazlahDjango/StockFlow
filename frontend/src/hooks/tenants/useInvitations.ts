import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    acceptInvitationThunk,
    clearInvitationError,
    clearInvitations,
    declineInvitationThunk,
    fetchPendingInvitations,
    revokeInvitationThunk,
} from "@/store/tenants";
import {
    selectInvitationCount,
    selectInvitationError,
    selectInvitationIsLoading,
    selectInvitationItems,
    selectInvitationStatus,
    selectPendingInvitations,
} from "@/store/tenants/selectors";
import type { InvitationStatus, InvitationTokenDto } from "@/types/tenants";

export const useInvitations = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectInvitationItems);
    const pending = useAppSelector(selectPendingInvitations);
    const count = useAppSelector(selectInvitationCount);
    const status = useAppSelector(selectInvitationStatus);
    const error = useAppSelector(selectInvitationError);
    const isLoading = useAppSelector(selectInvitationIsLoading);
    const list = useCallback((slug: string) => dispatch(fetchPendingInvitations(slug)).unwrap(), [dispatch]);
    const revoke = useCallback((slug: string, invitationId: number) => dispatch(revokeInvitationThunk({ slug, invitationId })).unwrap(), [dispatch]);
    const accept = useCallback((payload: InvitationTokenDto) => dispatch(acceptInvitationThunk(payload)).unwrap(), [dispatch]);
    const decline = useCallback((payload: InvitationTokenDto) => dispatch(declineInvitationThunk(payload)).unwrap(), [dispatch]);
    const byStatus = useCallback((invitationStatus: InvitationStatus) => items.filter((entry) => entry.status === invitationStatus), [items]);
    const byId = useCallback((invitationId: number) => items.find((entry) => entry.id === invitationId), [items]);
    const clear = useCallback(() => dispatch(clearInvitations()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearInvitationError()), [dispatch]);

    return {
        data: { items, pending, count },
        selectors: { byId, byStatus },
        status,
        error,
        isLoading,
        actions: { list, revoke, accept, decline, clear, clearError },
    };
};