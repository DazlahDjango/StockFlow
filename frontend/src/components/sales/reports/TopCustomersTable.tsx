// frontend/src/components/sales/reports/TopCustomersTable.tsx

import { MoneyText, SalesTableShell } from "../common";
import type { TopCustomerRow } from "@/types/sales";

interface TopCustomersTableProps {
    data: TopCustomerRow[] | null;
    isLoading?: boolean;
}

export const TopCustomersTable = ({ data, isLoading }: TopCustomersTableProps) => {
    const header = (
        <tr>
            <th>Customer</th>
            <th className="sls-text-right">Orders</th>
            <th className="sls-text-right">Total Value</th>
        </tr>
    );

    const rows = data ?? [];

    return (
        <div className="sls-card sls-report-card">
            <h3 className="sls-card-title">Top Customers</h3>
            <SalesTableShell isLoading={!!isLoading} isEmpty={rows.length === 0} header={<table className="sls-table sls-table-sm"><thead>{header}</thead></table>}>
                <table className="sls-table sls-table-sm">
                    <thead>{header}</thead>
                    <tbody>
                        {rows.map((r) => (
                            <tr key={r.customer_id}>
                                <td>
                                    <div className="sls-table-primary">
                                        <span className="sls-font-medium">{r.name}</span>
                                        <span className="sls-text-muted sls-text-sm">{r.customer_number}</span>
                                    </div>
                                </td>
                                <td className="sls-text-right">{r.order_count}</td>
                                <td className="sls-text-right"><MoneyText value={r.total_order_value} /></td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </SalesTableShell>
        </div>
    );
};

export default TopCustomersTable;