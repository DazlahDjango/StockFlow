// frontend/src/components/sales/reservations/ReservationTable.tsx

import { Eye, XCircle } from "lucide-react";
import { SalesStatusTag, QuantityText, SalesTableShell, SalesScopeGuard } from "../common";
import { describeReservationStatus } from "@/utils/sales";
import type { ReservationListItem } from "@/types/sales";

interface ReservationTableProps {
    items: ReservationListItem[];
    isLoading: boolean;
    onView: (id: string) => void;
    onRelease: (id: string) => void;
}

export const ReservationTable = ({ items, isLoading, onView, onRelease }: ReservationTableProps) => {
    const header = (
        <tr>
            <th>Reference</th>
            <th>Order Line</th>
            <th>Status</th>
            <th className="sls-text-right">Reserved Qty</th>
            <th>Expires</th>
            <th className="sls-text-right">Actions</th>
        </tr>
    );

    const renderRow = (res: ReservationListItem) => (
        <tr key={res.id} className="sls-table-row">
            <td><span className="sls-font-medium">{res.reference || res.id.slice(0, 8)}</span></td>
            <td className="sls-text-muted sls-text-sm">{res.line_id.slice(0, 8)}</td>
            <td><SalesStatusTag descriptor={describeReservationStatus(res.status)} size="sm" /></td>
            <td className="sls-text-right"><QuantityText value={res.quantity_reserved} /></td>
            <td className="sls-text-muted sls-text-sm">{res.expires_at ? new Date(res.expires_at).toLocaleString() : "Never"}</td>
            <td>
                <div className="sls-table-actions">
                    <button className="sls-icon-btn" onClick={() => onView(res.id)} title="View"><Eye size={16} /></button>
                    <SalesScopeGuard permissions={["sales.reservation.release"]}>
                        {["active", "partially_consumed"].includes(res.status) && (
                            <button className="sls-icon-btn sls-text-danger" onClick={() => onRelease(res.id)} title="Release"><XCircle size={16} /></button>
                        )}
                    </SalesScopeGuard>
                </div>
            </td>
        </tr>
    );

    return (
        <SalesTableShell isLoading={isLoading} isEmpty={items.length === 0} header={<table className="sls-table"><thead>{header}</thead></table>}>
            <table className="sls-table">
                <thead>{header}</thead>
                <tbody>{items.map(renderRow)}</tbody>
            </table>
        </SalesTableShell>
    );
};

export default ReservationTable;