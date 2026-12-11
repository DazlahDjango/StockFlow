// frontend/src/hooks/sales/useOrderConfirmation.ts

import { useCallback, useMemo } from "react";
import { orderConfirmationService } from "@/services/sales";
import type { SalesOrder, SalesOrderConfirmPayload } from "@/types/sales";

export interface UseOrderConfirmationResult {
    confirm: (orderId: string, payload?: SalesOrderConfirmPayload) => Promise<SalesOrder>;
    readiness: (orderId: string) => Promise<boolean>;
    autoConfirm: (orderId: string) => Promise<SalesOrder>;
}

export const useOrderConfirmation = (tenantSlug: string): UseOrderConfirmationResult => {
    const confirm = useCallback(async (orderId: string, payload?: SalesOrderConfirmPayload) => {
        return orderConfirmationService.confirm(tenantSlug, orderId, payload ?? {});
    }, [tenantSlug]);

    const readiness = useCallback(async (orderId: string) => {
        const result = await orderConfirmationService.readiness(tenantSlug, orderId);
        return result.ready;
    }, [tenantSlug]);

    const autoConfirm = useCallback(async (orderId: string) => {
        return orderConfirmationService.autoConfirm(tenantSlug, orderId);
    }, [tenantSlug]);

    return useMemo(() => ({
        confirm,
        readiness,
        autoConfirm,
    }), [confirm, readiness, autoConfirm]);
};