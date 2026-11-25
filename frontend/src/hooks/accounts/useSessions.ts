import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    fetchSessionsThunk,
    revokeSessionThunk,
    revokeAllSessionsThunk,
    selectSessionList,
    selectSessionPagination,
    selectSessionLoading,
    selectSessionSubmitting,
    selectSessionError
} from "@/store/accounts";
import type { SessionListParams } from "@/types/accounts";

export const useSessions = () => {
    const dispatch = useAppDispatch();

    const sessions = useAppSelector(selectSessionList);
    const pagination = useAppSelector(selectSessionPagination);
    const loading = useAppSelector(selectSessionLoading);
    const submitting = useAppSelector(selectSessionSubmitting);
    const error = useAppSelector(selectSessionError);

    const listSessions = useCallback((tenantSlug: string, params?: SessionListParams) => {
        return dispatch(fetchSessionsThunk({ tenantSlug, params })).unwrap();
    }, [dispatch]);

    const revokeSession = useCallback((tenantSlug: string, sessionId: string) => {
        return dispatch(revokeSessionThunk({ tenantSlug, sessionId })).unwrap();
    }, [dispatch]);

    const revokeAllSessions = useCallback((tenantSlug: string) => {
        return dispatch(revokeAllSessionsThunk({ tenantSlug })).unwrap();
    }, [dispatch]);

    return {
        sessions, pagination, loading, submitting, error,
        listSessions, revokeSession, revokeAllSessions
    };
};

export default useSessions;