// frontend/src/components/sales/customers/CustomerTable.tsx

import { Edit, Eye, ShieldAlert } from "lucide-react";
import { CustomerStatusBadge, MoneyText, SalesTableShell, SalesScopeGuard } from "../common";
import type { CustomerListItem } from "@/types/sales";

interface CustomerTableProps {
    items: CustomerListItem[];
    isLoading: boolean;
    onView: (id: string) => void;
    onEdit: (id: string) => void;
    onBlacklist: (id: string) => void;
    emptyAction?: React.ReactNode;
}

export const CustomerTable = ({ items, isLoading, onView, onEdit, onBlacklist, emptyAction }: CustomerTableProps) => {
    const header = (
        <tr>
            <th>Customer</th>
            <th>Type / Tier</th>
            <th>Contact</th>
            <th>Status</th>
            <th className="sls-text-right">Credit Limit</th>
            <th className="sls-text-right">Credit Used</th>
            <th className="sls-text-right">Actions</th>
        </tr>
    );

    const renderRow = (customer: CustomerListItem) => (
        <tr key={customer.id} className="sls-table-row">
            <td>
                <div className="sls-table-primary">
                    <span className="sls-font-medium">{customer.name}</span>
                    <span className="sls-text-muted sls-text-sm">{customer.customer_number}</span>
                </div>
            </td>
            <td>
                <div className="sls-flex-col">
                    <span className="sls-text-sm">{customer.customer_type}</span>
                    <span className="sls-text-muted sls-text-sm">{customer.tier}</span>
                </div>
            </td>
            <td>
                <div className="sls-flex-col">
                    <span className="sls-text-sm">{customer.email || "—"}</span>
                    <span className="sls-text-muted sls-text-sm">{customer.phone || "—"}</span>
                </div>
            </td>
            <td><CustomerStatusBadge status={customer.status} size="sm" /></td>
            <td className="sls-text-right"><MoneyText value={customer.credit_limit} currency={customer.currency} variant="muted" /></td>
            <td className="sls-text-right"><MoneyText value={customer.credit_used} currency={customer.currency} /></td>
            <td>
                <div className="sls-table-actions">
                    <button className="sls-icon-btn" onClick={() => onView(customer.id)} title="View Details">
                        <Eye size={16} />
                    </button>
                    <SalesScopeGuard permissions={["sales.customer.edit"]}>
                        <button className="sls-icon-btn" onClick={() => onEdit(customer.id)} title="Edit Customer">
                            <Edit size={16} />
                        </button>
                    </SalesScopeGuard>
                    <SalesScopeGuard permissions={["sales.customer.blacklist"]}>
                        <button className="sls-icon-btn sls-text-danger" onClick={() => onBlacklist(customer.id)} title="Blacklist">
                            <ShieldAlert size={16} />
                        </button>
                    </SalesScopeGuard>
                </div>
            </td>
        </tr>
    );

    return (
        <SalesTableShell
            isLoading={isLoading}
            isEmpty={items.length === 0}
            emptyTitle="No customers found"
            emptyDescription="Get started by creating a new customer record."
            emptyAction={emptyAction}
            header={<table className="sls-table"><thead>{header}</thead></table>}
        >
            <table className="sls-table">
                <thead>{header}</thead>
                <tbody>{items.map(renderRow)}</tbody>
            </table>
        </SalesTableShell>
    );
};

export default CustomerTable;