// frontend/src/components/sales/orders/OrderPendingAvailabilityPanel.tsx

import { AlertTriangle } from "lucide-react";
import { QuantityText, SalesSkeleton } from "../common";
import type { SalesOrderPendingAvailabilityRow } from "@/types/sales";

interface OrderPendingAvailabilityPanelProps {
    rows: SalesOrderPendingAvailabilityRow[] | null;
    isLoading?: boolean;
}

export const OrderPendingAvailabilityPanel = ({ rows, isLoading }: OrderPendingAvailabilityPanelProps) => {
    if (isLoading) return <SalesSkeleton variant="row" count={3} />;
    if (!rows || rows.length === 0) return <div className="sls-text-muted sls-text-sm">No availability issues detected.</div>;

    const hasShortfall = rows.some((r) => parseFloat(r.shortfall) > 0);

    return (
        <div className="sls-availability-panel">
            {hasShortfall && (
                <div className="sls-alert sls-alert-warning sls-mb-4">
                    <AlertTriangle size={16} />
                    <span>Some items have insufficient availability.</span>
                </div>
            )}
            <table className="sls-table sls-table-sm">
                <thead>
                    <tr>
                        <th>SKU</th>
                        <th className="sls-text-right">Requested</th>
                        <th className="sls-text-right">Available</th>
                        <th className="sls-text-right">Shortfall</th>
                    </tr>
                </thead>
                <tbody>
                    {rows.map((row) => (
                        <tr key={row.line_id}>
                            <td>{row.sku}</td>
                            <td className="sls-text-right"><QuantityText value={row.requested} /></td>
                            <td className="sls-text-right"><QuantityText value={row.available_quantity} variant="positive" /></td>
                            <td className="sls-text-right"><QuantityText value={row.shortfall} variant={parseFloat(row.shortfall) > 0 ? "negative" : "muted"} /></td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default OrderPendingAvailabilityPanel;