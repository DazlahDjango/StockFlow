// frontend/src/components/sales/policies/PolicyTable.tsx

import { Eye, Edit } from "lucide-react";
import { SalesStatusTag, SalesTableShell } from "../common";
import type { SalesPolicyListItem } from "@/types/sales";

interface PolicyTableProps {
    items: SalesPolicyListItem[];
    isLoading: boolean;
    onView: (id: string) => void;
    onEdit: (id: string) => void;
}

export const PolicyTable = ({ items, isLoading, onView, onEdit }: PolicyTableProps) => {
    const header = (
        <tr>
            <th>Key</th>
            <th>Group</th>
            <th>Status</th>
            <th>Flags</th>
            <th className="sls-text-right">Actions</th>
        </tr>
    );

    const renderRow = (p: SalesPolicyListItem) => (
        <tr key={p.id} className="sls-table-row">
            <td><span className="sls-font-medium">{p.key}</span></td>
            <td>{p.group || "—"}</td>
            <td><SalesStatusTag descriptor={{ label: p.is_enabled ? "Enabled" : "Disabled", tone: p.is_enabled ? "success" : "neutral" }} size="sm" /></td>
            <td className="sls-text-sm sls-text-muted">{p.is_required ? "Required" : "Optional"} | {p.is_overridable ? "Overridable" : "Locked"}</td>
            <td>
                <div className="sls-table-actions">
                    <button className="sls-icon-btn" onClick={() => onView(p.id)} title="View"><Eye size={16} /></button>
                    <button className="sls-icon-btn" onClick={() => onEdit(p.id)} title="Edit"><Edit size={16} /></button>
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

export default PolicyTable;