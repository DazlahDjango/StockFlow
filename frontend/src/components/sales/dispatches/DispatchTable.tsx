// frontend/src/components/sales/dispatches/DispatchTable.tsx

import { Eye, PlayCircle } from "lucide-react";
import { SalesStatusTag, QuantityText, SalesTableShell, SalesScopeGuard } from "../common";
import { describeDispatchStatus } from "@/utils/sales";
import type { DispatchListItem } from "@/types/sales";

interface DispatchTableProps {
    items: DispatchListItem[];
    isLoading: boolean;
    onView: (id: string) => void;
    onMarkInTransit: (id: string) => void;
}

export const DispatchTable = ({ items, isLoading, onView, onMarkInTransit }: DispatchTableProps) => {
    const header = (
        <tr>
            <th>Dispatch #</th>
            <th>Order</th>
            <th>Status</th>
            <th>Carrier</th>
            <th className="sls-text-right">Qty</th>
            <th className="sls-text-right">Actions</th>
        </tr>
    );

    const renderRow = (d: DispatchListItem) => (
        <tr key={d.id} className="sls-table-row">
            <td><span className="sls-font-medium">{d.dispatch_number}</span></td>
            <td className="sls-text-sm sls-text-muted">{d.order_id.slice(0, 8)}</td>
            <td><SalesStatusTag descriptor={describeDispatchStatus(d.status)} size="sm" /></td>
            <td>{d.carrier || "—"}</td>
            <td className="sls-text-right"><QuantityText value={d.quantity_dispatched} /></td>
            <td>
                <div className="sls-table-actions">
                    <button className="sls-icon-btn" onClick={() => onView(d.id)} title="View"><Eye size={16} /></button>
                    <SalesScopeGuard permissions={["sales.dispatch.confirm"]}>
                        {["draft", "ready"].includes(d.status) && (
                            <button className="sls-icon-btn sls-text-success" onClick={() => onMarkInTransit(d.id)} title="Mark In Transit"><PlayCircle size={16} /></button>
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

export default DispatchTable;