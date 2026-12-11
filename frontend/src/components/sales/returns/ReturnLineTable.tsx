// frontend/src/components/sales/returns/ReturnLineTable.tsx

import { SalesTableShell, QuantityText, MoneyText } from "../common";
import { ReturnDispositionBadge } from "./ReturnDispositionBadge";
import type { ReturnOrderLine } from "@/types/sales";

interface ReturnLineTableProps {
    lines: ReturnOrderLine[];
    isLoading?: boolean;
}

export const ReturnLineTable = ({ lines, isLoading }: ReturnLineTableProps) => {
    const header = (
        <tr>
            <th>SKU</th>
            <th className="sls-text-right">Qty Returned</th>
            <th className="sls-text-right">Qty Processed</th>
            <th>Disposition</th>
            <th className="sls-text-right">Refund</th>
        </tr>
    );

    const renderRow = (line: ReturnOrderLine) => (
        <tr key={line.id} className="sls-table-row">
            <td>
                <div className="sls-table-primary">
                    <span className="sls-font-medium">{line.product_name}</span>
                    <span className="sls-text-muted sls-text-sm">{line.sku}</span>
                </div>
            </td>
            <td className="sls-text-right"><QuantityText value={line.quantity_returned} /></td>
            <td className="sls-text-right"><QuantityText value={line.quantity_processed} variant="muted" /></td>
            <td><ReturnDispositionBadge disposition={line.disposition} size="sm" /></td>
            <td className="sls-text-right"><MoneyText value={line.refund_amount} /></td>
        </tr>
    );

    return (
        <SalesTableShell isLoading={!!isLoading} isEmpty={lines.length === 0} header={<table className="sls-table"><thead>{header}</thead></table>}>
            <table className="sls-table">
                <thead>{header}</thead>
                <tbody>{lines.map(renderRow)}</tbody>
            </table>
        </SalesTableShell>
    );
};

export default ReturnLineTable;