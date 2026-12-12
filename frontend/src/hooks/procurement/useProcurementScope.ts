import { useCallback, useMemo } from "react";
import { useAppSelector } from "@/store/hooks";
import { selectHasAnyError, selectAnyMutationLoading } from "@/store/procurement";

export const useProcurementScope = (tenantSlug: string | null | undefined) => {
    const hasError = useAppSelector(selectHasAnyError);
    const anyMutating = useAppSelector(selectAnyMutationLoading);

    const isReady = Boolean(tenantSlug);

    const guard = useCallback((callback: () => void) => {
        if (!tenantSlug) {
            return;
        }
        callback();
    }, [tenantSlug]);

    return useMemo(() => ({ tenantSlug: tenantSlug ?? null, isReady, hasError, anyMutating, guard }), [tenantSlug, isReady, hasError, anyMutating, guard]);
};