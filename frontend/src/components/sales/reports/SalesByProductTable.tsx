// frontend/src/components/sales/reports/SalesByProductTable.tsx

import { MoneyText, QuantityText, SalesTableShell } from "../common";
import type { SalesByProductRow } from "@/types/sales";

interface SalesByProductTableProps {
    data: SalesByProductRow[] | null;
    isLoading?: boolean;
}

export const SalesByProductTable = ({ data, isLoading }: SalesByProductTableProps) => {
    const header = (
        <tr>
            <th>Product</th>
            <th className="sls-text-right">Qty</th>
            <th className="sls-text-right">Revenue</th>
        </tr>
    );

    const rows = data ?? [];

    return (
        <div className="sls-card sls-report-card">
            <h3 className="sls-card-title">Sales by Product</h3>
            <SalesTableShell isLoading={!!isLoading} isEmpty={rows.length === 0} header={<table className="sls-table sls-table-sm"><thead>{header}</thead></table>}>
                <table className="sls-table sls-table-sm">
                    <thead>{header}</thead>
                    <tbody>
                        {rows.map((r) => (
                            <tr key={r.sku}>
                                <td>
                                    <div className="sls-table-primary">
                                        <span className="sls-font-medium">{r.product_name}</span>
                                        <span className="sls-text-muted sls-text-sm">{r.sku}</span>
                                    </div>
                                </td>
                                <td className="sls-text-right"><QuantityText value={r.total_quantity} /></td>
                                <td className="sls-text-right"><MoneyText value={r.total_amount} /></td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </SalesTableShell>
        </div>
    );
};

export default SalesByProductTable;