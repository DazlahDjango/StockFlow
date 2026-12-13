import { INVENTORY_API } from "@/constants/api/inventory";
import { InventoryBaseService, type InventoryRequestOptions } from "./base.service";
import type { ReconciliationReport } from "@/types/inventory";

export class ReconciliationService extends InventoryBaseService {
    async run(tenantSlug: string, options?: InventoryRequestOptions): Promise<ReconciliationReport> {
        return this.request<ReconciliationReport>({
            method: "GET",
            url: INVENTORY_API.reconciliation.run(tenantSlug),
        }, options);
    }
}

export const reconciliationService = new ReconciliationService();