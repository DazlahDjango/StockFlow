import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    sendInvitationThunk,
    acceptInvitationThunk,
    revokeInvitationThunk,
    selectInvitationList,
    selectInvitationLoading,
    selectInvitationSubmitting,
    selectInvitationError
} from "@/store/accounts";
import type { InvitationSendPayload, InvitationAcceptPayload } from "@/types/accounts";

export const useInvitations = () => {
    const dispatch = useAppDispatch();

    const invitations = useAppSelector(selectInvitationList);
    const loading = useAppSelector(selectInvitationLoading);
    const submitting = useAppSelector(selectInvitationSubmitting);
    const error = useAppSelector(selectInvitationError);

    const sendInvitation = useCallback((tenantSlug: string, payload: InvitationSendPayload) => {
        return dispatch(sendInvitationThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const acceptInvitation = useCallback((tenantSlug: string, payload: InvitationAcceptPayload) => {
        return dispatch(acceptInvitationThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const revokeInvitation = useCallback((tenantSlug: string, invitationId: string) => {
        return dispatch(revokeInvitationThunk({ tenantSlug, invitationId })).unwrap();
    }, [dispatch]);

    return {
        invitations, loading, submitting, error,
        sendInvitation, acceptInvitation, revokeInvitation
    };
};

export default useInvitations;