// frontend/src/components/sales/reservations/ReservationExpiringPanel.tsx

import { AlertTriangle } from "lucide-react";
import { QuantityText, SalesTableShell } from "../common";
import type { ReservationListItem } from "@/types/sales";

interface ReservationExpiringPanelProps {
    items: ReservationListItem[];
    isLoading: boolean;
    onRelease: (id: string) => void;
}

export const ReservationExpiringPanel = ({ items, isLoading, onRelease }: ReservationExpiringPanelProps) => {
    const header = (
        <tr>
            <th>Reference</th>
            <th className="sls-text-right">Qty</th>
            <th>Expires At</th>
            <th className="sls-text-right">Action</th>
        </tr>
    );

    return (
        <div className="sls-card sls-expiring-panel sls-border-warning sls-mt-6">
            <div className="sls-flex sls-items-center sls-gap-2 sls-mb-4">
                <AlertTriangle className="sls-text-warning" size={20} />
                <h3 className="sls-card-title sls-m-0 sls-text-warning">Expiring Soon</h3>
            </div>
            <SalesTableShell isLoading={isLoading} isEmpty={items.length === 0} header={<table className="sls-table sls-table-sm"><thead>{header}</thead></table>}>
                <table className="sls-table sls-table-sm">
                    <thead>{header}</thead>
                    <tbody>
                        {items.map((res) => (
                            <tr key={res.id} className="sls-table-row">
                                <td>{res.reference || res.id.slice(0, 8)}</td>
                                <td className="sls-text-right"><QuantityText value={res.quantity_reserved} /></td>
                                <td className="sls-text-danger">{res.expires_at ? new Date(res.expires_at).toLocaleString() : "—"}</td>
                                <td className="sls-text-right">
                                    <button className="sls-btn-text sls-text-danger" onClick={() => onRelease(res.id)}>Release</button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </SalesTableShell>
        </div>
    );
};

export default ReservationExpiringPanel;