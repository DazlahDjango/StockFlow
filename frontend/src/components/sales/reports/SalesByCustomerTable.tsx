// frontend/src/components/sales/reports/SalesByCustomerTable.tsx

import { MoneyText, SalesTableShell } from "../common";
import type { SalesByCustomerRow } from "@/types/sales";

interface SalesByCustomerTableProps {
    data: SalesByCustomerRow[] | null;
    isLoading?: boolean;
}

export const SalesByCustomerTable = ({ data, isLoading }: SalesByCustomerTableProps) => {
    const header = (
        <tr>
            <th>Customer</th>
            <th className="sls-text-right">Orders</th>
            <th className="sls-text-right">Total Amount</th>
        </tr>
    );

    const rows = data ?? [];

    return (
        <div className="sls-card sls-report-card">
            <h3 className="sls-card-title">Sales by Customer</h3>
            <SalesTableShell isLoading={!!isLoading} isEmpty={rows.length === 0} header={<table className="sls-table sls-table-sm"><thead>{header}</thead></table>}>
                <table className="sls-table sls-table-sm">
                    <thead>{header}</thead>
                    <tbody>
                        {rows.map((r) => (
                            <tr key={r.customer_id || "unknown"}>
                                <td>{r.customer_name}</td>
                                <td className="sls-text-right">{r.order_count}</td>
                                <td className="sls-text-right"><MoneyText value={r.total_amount} /></td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </SalesTableShell>
        </div>
    );
};

export default SalesByCustomerTable;