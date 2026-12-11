// frontend/src/components/sales/fulfilments/FulfilmentTable.tsx

import { Eye, PlayCircle, PackageCheck } from "lucide-react";
import { SalesStatusTag, QuantityText, SalesTableShell, SalesScopeGuard } from "../common";
import { describeFulfilmentStatus } from "@/utils/sales";
import type { FulfilmentListItem } from "@/types/sales";

interface FulfilmentTableProps {
    items: FulfilmentListItem[];
    isLoading: boolean;
    onView: (id: string) => void;
    onStartPicking: (id: string) => void;
}

export const FulfilmentTable = ({ items, isLoading, onView, onStartPicking }: FulfilmentTableProps) => {
    const header = (
        <tr>
            <th>Fulfilment</th>
            <th>Order ID</th>
            <th>Status</th>
            <th className="sls-text-right">Qty Fulfilled / Req</th>
            <th className="sls-text-right">Actions</th>
        </tr>
    );

    const renderRow = (f: FulfilmentListItem) => (
        <tr key={f.id} className="sls-table-row">
            <td>
                <div className="sls-table-primary">
                    <span className="sls-font-medium">{f.fulfilment_number}</span>
                    <span className="sls-text-muted sls-text-sm">{new Date(f.created_at).toLocaleDateString()}</span>
                </div>
            </td>
            <td className="sls-text-sm">{f.order_id.slice(0, 8)}</td>
            <td><SalesStatusTag descriptor={describeFulfilmentStatus(f.status)} size="sm" /></td>
            <td className="sls-text-right">
                <QuantityText value={f.quantity_fulfilled} /> / <QuantityText value={f.quantity_required} variant="muted" />
            </td>
            <td>
                <div className="sls-table-actions">
                    <button className="sls-icon-btn" onClick={() => onView(f.id)} title="View"><Eye size={16} /></button>
                    <SalesScopeGuard permissions={["sales.fulfilment.pick"]}>
                        {f.status === "pending" && (
                            <button className="sls-icon-btn sls-text-success" onClick={() => onStartPicking(f.id)} title="Start Picking"><PlayCircle size={16} /></button>
                        )}
                        {f.status === "ready_for_dispatch" && (
                            <PackageCheck size={16} className="sls-text-success" />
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

export default FulfilmentTable;