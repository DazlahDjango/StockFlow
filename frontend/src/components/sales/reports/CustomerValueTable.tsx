// frontend/src/components/sales/reports/CustomerValueTable.tsx

import { MoneyText, SalesTableShell } from "../common";
import type { CustomerValueRow } from "@/types/sales";

interface CustomerValueTableProps {
    data: CustomerValueRow[] | null;
    isLoading?: boolean;
}

export const CustomerValueTable = ({ data, isLoading }: CustomerValueTableProps) => {
    const header = (
        <tr>
            <th>Customer</th>
            <th className="sls-text-right">Orders</th>
            <th className="sls-text-right">Total</th>
            <th className="sls-text-right">Avg Order</th>
        </tr>
    );

    const rows = data ?? [];

    return (
        <div className="sls-card sls-report-card">
            <h3 className="sls-card-title">Customer Value</h3>
            <SalesTableShell isLoading={!!isLoading} isEmpty={rows.length === 0} header={<table className="sls-table sls-table-sm"><thead>{header}</thead></table>}>
                <table className="sls-table sls-table-sm">
                    <thead>{header}</thead>
                    <tbody>
                        {rows.map((r) => (
                            <tr key={r.customer_id || "unknown"}>
                                <td>{r.customer_name}</td>
                                <td className="sls-text-right">{r.order_count}</td>
                                <td className="sls-text-right"><MoneyText value={r.total_amount} /></td>
                                <td className="sls-text-right"><MoneyText value={r.avg_order_value} variant="muted" /></td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </SalesTableShell>
        </div>
    );
};

export default CustomerValueTable;