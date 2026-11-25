import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    clearDomainError,
    clearDomains,
    createDomainThunk,
    deleteDomainThunk,
    fetchDomains,
    verifyDomainThunk,
} from "@/store/tenants";
import {
    selectDomainCount,
    selectDomainError,
    selectDomainIsLoading,
    selectDomainItems,
    selectDomainStatus,
    selectPrimaryDomain,
} from "@/store/tenants/selectors";
import type { CreateDomainDto, TenantDomainStatus, VerifyDomainDto } from "@/types/tenants";

export const useDomains = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectDomainItems);
    const primary = useAppSelector(selectPrimaryDomain);
    const count = useAppSelector(selectDomainCount);
    const status = useAppSelector(selectDomainStatus);
    const error = useAppSelector(selectDomainError);
    const isLoading = useAppSelector(selectDomainIsLoading);
    const list = useCallback((slug: string) => dispatch(fetchDomains(slug)).unwrap(), [dispatch]);
    const create = useCallback((slug: string, payload: CreateDomainDto) => dispatch(createDomainThunk({ slug, payload })).unwrap(), [dispatch]);
    const verify = useCallback((slug: string, domainId: number, payload: VerifyDomainDto) => dispatch(verifyDomainThunk({ slug, domainId, payload })).unwrap(), [dispatch]);
    const remove = useCallback((slug: string, domainId: number) => dispatch(deleteDomainThunk({ slug, domainId })).unwrap(), [dispatch]);
    const byId = useCallback((domainId: number) => items.find((entry) => entry.id === domainId), [items]);
    const byStatus = useCallback((domainStatus: TenantDomainStatus) => items.filter((entry) => entry.status === domainStatus), [items]);
    const clear = useCallback(() => dispatch(clearDomains()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearDomainError()), [dispatch]);

    return {
        data: { items, primary, count },
        selectors: { byId, byStatus },
        status,
        error,
        isLoading,
        actions: { list, create, verify, remove, clear, clearError },
    };
};