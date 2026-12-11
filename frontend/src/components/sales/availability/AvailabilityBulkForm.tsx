// frontend/src/components/sales/availability/AvailabilityBulkForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions, SalesTableShell } from "../common";
import { useAvailability } from "@/hooks/sales";
import type { AvailabilitySnapshot } from "@/types/sales";

interface AvailabilityBulkFormProps {
    tenantSlug: string;
}

export const AvailabilityBulkForm = ({ tenantSlug }: AvailabilityBulkFormProps) => {
    const { loadBulk } = useAvailability(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);
    const [results, setResults] = useState<Record<string, AvailabilitySnapshot> | null>(null);
    const [productIds, setProductIds] = useState("");
    const [warehouseId, setWarehouseId] = useState("");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        const ids = productIds.split(",").map(s => s.trim()).filter(Boolean);
        if (ids.length === 0) return;

        setIsLoading(true);
        try {
            const res = await loadBulk({ product_ids: ids, warehouse_id: warehouseId || undefined });
            setResults(res);
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
        }
    };

    const header = (
        <tr>
            <th>Product ID</th>
            <th className="sls-text-right">Available</th>
            <th className="sls-text-right">On Hand</th>
        </tr>
    );

    return (
        <div className="sls-card">
            <h3 className="sls-card-title">Bulk Availability Check</h3>
            <form onSubmit={handleSubmit} className="sls-form sls-mt-4">
                <SalesFormField label="Product IDs (comma separated)" required>
                    <input type="text" className="sls-input" required placeholder="sku-1, sku-2, sku-3" value={productIds} onChange={(e) => setProductIds(e.target.value)} />
                </SalesFormField>
                <SalesFormField label="Warehouse ID (Optional)">
                    <input type="text" className="sls-input" value={warehouseId} onChange={(e) => setWarehouseId(e.target.value)} />
                </SalesFormField>
                <SalesFormActions submitLabel="Check Bulk" onCancel={() => { }} isSubmitting={isLoading} isDirty={productIds.length > 0} />
            </form>

            {results && (
                <div className="sls-mt-6">
                    <SalesTableShell isLoading={false} isEmpty={Object.keys(results).length === 0} header={<table className="sls-table"><thead>{header}</thead></table>}>
                        <table className="sls-table">
                            <thead>{header}</thead>
                            <tbody>
                                {Object.entries(results).map(([id, snapshot]) => (
                                    <tr key={id} className="sls-table-row">
                                        <td>{id}</td>
                                        <td className={`sls-text-right ${parseFloat(snapshot.available_quantity) > 0 ? "sls-text-success" : "sls-text-danger"}`}>{snapshot.available_quantity}</td>
                                        <td className="sls-text-right">{snapshot.on_hand}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </SalesTableShell>
                </div>
            )}
        </div>
    );
};

export default AvailabilityBulkForm;