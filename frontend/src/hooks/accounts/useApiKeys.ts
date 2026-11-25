import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    fetchApiKeysThunk,
    createApiKeyThunk,
    revokeApiKeyThunk,
    selectApiKeyList,
    selectApiKeyLoading,
    selectApiKeySubmitting,
    selectApiKeyError
} from "@/store/accounts";
import type { APIKeyCreatePayload } from "@/types/accounts";

export const useApiKeys = () => {
    const dispatch = useAppDispatch();

    const apiKeys = useAppSelector(selectApiKeyList);
    const loading = useAppSelector(selectApiKeyLoading);
    const submitting = useAppSelector(selectApiKeySubmitting);
    const error = useAppSelector(selectApiKeyError);

    const listApiKeys = useCallback((tenantSlug: string) => {
        return dispatch(fetchApiKeysThunk({ tenantSlug })).unwrap();
    }, [dispatch]);

    const createApiKey = useCallback((tenantSlug: string, payload: APIKeyCreatePayload) => {
        return dispatch(createApiKeyThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const revokeApiKey = useCallback((tenantSlug: string, keyId: string) => {
        return dispatch(revokeApiKeyThunk({ tenantSlug, keyId })).unwrap();
    }, [dispatch]);

    return {
        apiKeys, loading, submitting, error,
        listApiKeys, createApiKey, revokeApiKey
    };
};

export default useApiKeys;