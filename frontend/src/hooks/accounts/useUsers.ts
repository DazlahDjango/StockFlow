import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    fetchUsersThunk,
    fetchUserThunk,
    createUserThunk,
    updateUserThunk,
    deleteUserThunk,
    activateUserThunk,
    deactivateUserThunk,
    selectUserList,
    selectUserPagination,
    selectUser,
    selectUserListLoading,
    selectUserSubmitting,
    selectUserError
} from "@/store/accounts";
import type { UserCreatePayload, UserUpdatePayload, UserListParams } from "@/types/accounts";

export const useUsers = () => {
    const dispatch = useAppDispatch();

    const users = useAppSelector(selectUserList);
    const pagination = useAppSelector(selectUserPagination);
    const selectedUser = useAppSelector(selectUser);
    const loading = useAppSelector(selectUserListLoading);
    const submitting = useAppSelector(selectUserSubmitting);
    const error = useAppSelector(selectUserError);

    const listUsers = useCallback((tenantSlug: string, params?: UserListParams) => {
        return dispatch(fetchUsersThunk({ tenantSlug, params })).unwrap();
    }, [dispatch]);

    const getUser = useCallback((tenantSlug: string, userId: string) => {
        return dispatch(fetchUserThunk({ tenantSlug, userId })).unwrap();
    }, [dispatch]);

    const createUser = useCallback((tenantSlug: string, payload: UserCreatePayload) => {
        return dispatch(createUserThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const updateUser = useCallback((tenantSlug: string, userId: string, payload: Partial<UserUpdatePayload>) => {
        return dispatch(updateUserThunk({ tenantSlug, userId, payload })).unwrap();
    }, [dispatch]);

    const deleteUser = useCallback((tenantSlug: string, userId: string) => {
        return dispatch(deleteUserThunk({ tenantSlug, userId })).unwrap();
    }, [dispatch]);

    const activateUser = useCallback((tenantSlug: string, userId: string) => {
        return dispatch(activateUserThunk({ tenantSlug, userId })).unwrap();
    }, [dispatch]);

    const deactivateUser = useCallback((tenantSlug: string, userId: string) => {
        return dispatch(deactivateUserThunk({ tenantSlug, userId })).unwrap();
    }, [dispatch]);

    return {
        users, pagination, selectedUser, loading, submitting, error,
        listUsers, getUser, createUser, updateUser, deleteUser, activateUser, deactivateUser
    };
};

export default useUsers;