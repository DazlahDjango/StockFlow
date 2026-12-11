// frontend/src/components/sales/customers/CustomerContactTable.tsx

import { Edit, Star, XCircle } from "lucide-react";
import { SalesStatusTag, SalesTableShell, SalesScopeGuard } from "../common";
import type { CustomerContactListItem } from "@/types/sales";

interface CustomerContactTableProps {
    items: CustomerContactListItem[];
    isLoading: boolean;
    onEdit: (id: string) => void;
    onSetPrimary: (id: string) => void;
    onDeactivate: (id: string) => void;
}

export const CustomerContactTable = ({ items, isLoading, onEdit, onSetPrimary, onDeactivate }: CustomerContactTableProps) => {
    const header = (
        <tr>
            <th>Name</th>
            <th>Role</th>
            <th>Email</th>
            <th>Phone</th>
            <th>Status</th>
            <th className="sls-text-right">Actions</th>
        </tr>
    );

    const renderRow = (contact: CustomerContactListItem) => (
        <tr key={contact.id} className="sls-table-row">
            <td>
                <div className="sls-table-primary">
                    <span className="sls-font-medium">{contact.first_name} {contact.last_name}</span>
                    {contact.is_primary && <span className="sls-text-xs sls-text-success">Primary Contact</span>}
                </div>
            </td>
            <td className="sls-capitalize">{contact.contact_type}</td>
            <td>{contact.email || "—"}</td>
            <td>{contact.phone || contact.mobile || "—"}</td>
            <td>
                <SalesStatusTag descriptor={{ label: contact.is_active ? "Active" : "Inactive", tone: contact.is_active ? "success" : "danger" }} size="sm" />
            </td>
            <td>
                <div className="sls-table-actions">
                    <SalesScopeGuard permissions={["sales.customer.edit"]}>
                        <button className="sls-icon-btn" onClick={() => onEdit(contact.id)} title="Edit Contact"><Edit size={16} /></button>
                        {!contact.is_primary && (
                            <button className="sls-icon-btn" onClick={() => onSetPrimary(contact.id)} title="Set as Primary"><Star size={16} /></button>
                        )}
                        {contact.is_active && (
                            <button className="sls-icon-btn sls-text-danger" onClick={() => onDeactivate(contact.id)} title="Deactivate"><XCircle size={16} /></button>
                        )}
                    </SalesScopeGuard>
                </div>
            </td>
        </tr>
    );

    return (
        <SalesTableShell
            isLoading={isLoading}
            isEmpty={items.length === 0}
            emptyTitle="No contacts"
            emptyDescription="Add contact persons for this customer."
            header={<table className="sls-table"><thead>{header}</thead></table>}
        >
            <table className="sls-table">
                <thead>{header}</thead>
                <tbody>{items.map(renderRow)}</tbody>
            </table>
        </SalesTableShell>
    );
};

export default CustomerContactTable;