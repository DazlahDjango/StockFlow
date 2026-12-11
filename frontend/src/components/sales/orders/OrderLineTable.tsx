// frontend/src/components/sales/orders/OrderLineTable.tsx

import { SalesTableShell, QuantityText, MoneyText } from "../common";
import type { SalesOrderLine } from "@/types/sales";

type OrderLineRow = Pick<SalesOrderLine, "id" | "product_name" | "sku" | "quantity_ordered" | "unit_price" | "subtotal" | "status">;

interface OrderLineTableProps {
    lines: OrderLineRow[];
    isLoading?: boolean;
}

export const OrderLineTable = ({ lines, isLoading }: OrderLineTableProps) => {
    const header = (
        <tr>
            <th>SKU / Item</th>
            <th className="sls-text-right">Qty</th>
            <th className="sls-text-right">Unit Price</th>
            <th className="sls-text-right">Subtotal</th>
            <th>Status</th>
        </tr>
    );

    const renderRow = (line: OrderLineRow) => (
        <tr key={line.id} className="sls-table-row">
            <td>
                <div className="sls-table-primary">
                    <span className="sls-font-medium">{line.product_name}</span>
                    <span className="sls-text-muted sls-text-sm">{line.sku}</span>
                </div>
            </td>
            <td className="sls-text-right"><QuantityText value={line.quantity_ordered} /></td>
            <td className="sls-text-right"><MoneyText value={line.unit_price} /></td>
            <td className="sls-text-right"><MoneyText value={line.subtotal} /></td>
            <td><span className="sls-text-sm">{line.status}</span></td>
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

export default OrderLineTable;