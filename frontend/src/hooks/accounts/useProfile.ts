import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    fetchProfileThunk,
    updateProfileThunk,
    uploadAvatarThunk,
    removeAvatarThunk,
    selectProfile,
    selectProfileLoading,
    selectProfileSubmitting,
    selectProfileError
} from "@/store/accounts";
import type { UserProfileUpdatePayload } from "@/types/accounts";

export const useProfile = () => {
    const dispatch = useAppDispatch();

    const profile = useAppSelector(selectProfile);
    const loading = useAppSelector(selectProfileLoading);
    const submitting = useAppSelector(selectProfileSubmitting);
    const error = useAppSelector(selectProfileError);

    const getProfile = useCallback((tenantSlug: string) => {
        return dispatch(fetchProfileThunk({ tenantSlug })).unwrap();
    }, [dispatch]);

    const updateProfile = useCallback((tenantSlug: string, payload: UserProfileUpdatePayload) => {
        return dispatch(updateProfileThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const uploadAvatar = useCallback((tenantSlug: string, file: File) => {
        return dispatch(uploadAvatarThunk({ tenantSlug, file })).unwrap();
    }, [dispatch]);

    const removeAvatar = useCallback((tenantSlug: string) => {
        return dispatch(removeAvatarThunk({ tenantSlug })).unwrap();
    }, [dispatch]);

    return {
        profile, loading, submitting, error,
        getProfile, updateProfile, uploadAvatar, removeAvatar
    };
};

export default useProfile;