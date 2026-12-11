// frontend/src/components/sales/availability/AvailabilityCheckForm.tsx

import { useState } from "react";
import { SalesFormField, QuantityText, SalesLoadingIndicator, SalesStatusTag } from "../common";
import { useAvailability } from "@/hooks/sales";
import type { AvailabilityCheckResponse } from "@/types/sales";

interface AvailabilityCheckFormProps {
    tenantSlug: string;
}

export const AvailabilityCheckForm = ({ tenantSlug }: AvailabilityCheckFormProps) => {
    const { runCheck } = useAvailability(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);
    const [result, setResult] = useState<AvailabilityCheckResponse | null>(null);
    const [formData, setFormData] = useState({ productId: "", quantity: "1", warehouseId: "" });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsLoading(true);
        setResult(null);
        try {
            const res = await runCheck({ product_id: formData.productId, quantity: formData.quantity, warehouse_id: formData.warehouseId || undefined });
            setResult(res);
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="sls-card">
            <h3 className="sls-card-title">Quick Availability Check</h3>
            <form onSubmit={handleSubmit} className="sls-form sls-mt-4">
                <div className="sls-form-row">
                    <SalesFormField label="Product ID" required>
                        <input type="text" className="sls-input" required value={formData.productId} onChange={(e) => setFormData({ ...formData, productId: e.target.value })} />
                    </SalesFormField>
                    <SalesFormField label="Quantity Required" required>
                        <input type="number" className="sls-input" required min="0.001" step="0.001" value={formData.quantity} onChange={(e) => setFormData({ ...formData, quantity: e.target.value })} />
                    </SalesFormField>
                </div>
                <SalesFormField label="Warehouse ID (Optional)">
                    <input type="text" className="sls-input" value={formData.warehouseId} onChange={(e) => setFormData({ ...formData, warehouseId: e.target.value })} />
                </SalesFormField>

                <button type="submit" className="sls-btn sls-btn-secondary sls-mt-2" disabled={isLoading}>
                    {isLoading ? <SalesLoadingIndicator size="sm" /> : "Check Availability"}
                </button>
            </form>

            {result && (
                <div className={`sls-alert sls-mt-4 ${result.available ? "sls-alert-success" : "sls-alert-danger"}`}>
                    <div className="sls-flex-col sls-gap-2">
                        <div className="sls-flex sls-justify-between">
                            <span>Requested:</span>
                            <QuantityText value={result.requested} />
                        </div>
                        <div className="sls-flex sls-justify-between">
                            <span>Available:</span>
                            <QuantityText value={result.available_quantity} variant="positive" />
                        </div>
                        {!result.available && (
                            <div className="sls-flex sls-justify-between sls-font-bold sls-text-danger">
                                <span>Shortfall:</span>
                                <QuantityText value={result.shortfall} variant="negative" />
                            </div>
                        )}
                        {result.backorder_permitted && (
                            <SalesStatusTag descriptor={{ label: "Backorders Allowed", tone: "warning" }} />
                        )}
                    </div>
                </div>
            )}
        </div>
    );
};

export default AvailabilityCheckForm;