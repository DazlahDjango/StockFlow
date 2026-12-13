import { useCallback, useEffect } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { runReconciliation, clearReconciliationError } from "@/store/inventory";
import { selectReconciliationReport, selectReconciliationLoading, selectReconciliationError, selectReconciliationViolations, selectReconciliationHasViolations, selectReconciliationViolationCount } from "@/store/inventory";

export const useReconciliation = (tenantSlug: string, autoRun: boolean = true) => {
    const dispatch = useAppDispatch();
    const report = useAppSelector(selectReconciliationReport);
    const loading = useAppSelector(selectReconciliationLoading);
    const error = useAppSelector(selectReconciliationError);
    const violations = useAppSelector(selectReconciliationViolations);
    const hasViolations = useAppSelector(selectReconciliationHasViolations);
    const violationCount = useAppSelector(selectReconciliationViolationCount);

    const run = useCallback(async () => {
        if (!tenantSlug) {
            throw new Error("Tenant slug is required to run reconciliation.");
        }
        return await dispatch(runReconciliation({ tenantSlug })).unwrap();
    }, [dispatch, tenantSlug]);

    useEffect(() => {
        if (autoRun && tenantSlug) {
            run().catch(() => undefined);
        }
    }, [autoRun, run, tenantSlug]);

    const clearError = useCallback(() => {
        dispatch(clearReconciliationError());
    }, [dispatch]);

    return { report, violations, hasViolations, violationCount, loading, error, run, clearError };
};