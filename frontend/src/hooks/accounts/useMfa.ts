import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    fetchMfaDevicesThunk,
    enrollMfaThunk,
    confirmMfaThunk,
    disableMfaThunk,
    removeMfaDeviceThunk,
    selectMfaDeviceList,
    selectMfaLoading,
    selectMfaSubmitting,
    selectMfaError
} from "@/store/accounts";
import type { MFAEnrollStartPayload, MFAEnrollConfirmPayload, MFADisablePayload } from "@/types/accounts";

export const useMfa = () => {
    const dispatch = useAppDispatch();

    const devices = useAppSelector(selectMfaDeviceList);
    const loading = useAppSelector(selectMfaLoading);
    const submitting = useAppSelector(selectMfaSubmitting);
    const error = useAppSelector(selectMfaError);

    const listDevices = useCallback((tenantSlug: string) => {
        return dispatch(fetchMfaDevicesThunk({ tenantSlug })).unwrap();
    }, [dispatch]);

    const enrollMfa = useCallback((tenantSlug: string, payload: MFAEnrollStartPayload) => {
        return dispatch(enrollMfaThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const confirmMfa = useCallback((tenantSlug: string, payload: MFAEnrollConfirmPayload) => {
        return dispatch(confirmMfaThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const disableMfa = useCallback((tenantSlug: string, payload: MFADisablePayload) => {
        return dispatch(disableMfaThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const removeDevice = useCallback((tenantSlug: string, deviceId: string) => {
        return dispatch(removeMfaDeviceThunk({ tenantSlug, deviceId })).unwrap();
    }, [dispatch]);

    return {
        devices, loading, submitting, error,
        listDevices, enrollMfa, confirmMfa, disableMfa, removeDevice
    };
};

export default useMfa;