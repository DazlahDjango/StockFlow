import { useMemo } from "react";
import { useAppSelector } from "@/store/hooks";
import { selectHasAnyError, selectAnyMutationLoading } from "@/store/inventory";

export const useInventoryScope = (tenantSlug: string) => {
    const hasAnyError = useAppSelector(selectHasAnyError);
    const isAnyMutationLoading = useAppSelector(selectAnyMutationLoading);

    const scope = useMemo(() => ({ tenantSlug }), [tenantSlug]);

    return { scope, hasAnyError, isAnyMutationLoading };
};