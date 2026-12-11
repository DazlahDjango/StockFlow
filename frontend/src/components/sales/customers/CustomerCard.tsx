// frontend/src/components/sales/customers/CustomerCard.tsx

import { Building2, Mail, Phone } from "lucide-react";
import { CustomerStatusBadge, MoneyText, CustomerBadge, SalesScopeGuard } from "../common";
import type { CustomerListItem } from "@/types/sales";

interface CustomerCardProps {
    customer: CustomerListItem;
    onView: (id: string) => void;
    onEdit: (id: string) => void;
}

export const CustomerCard = ({ customer, onView, onEdit }: CustomerCardProps) => {
    return (
        <div className="sls-card sls-customer-card" onClick={() => onView(customer.id)}>
            <div className="sls-card-header">
                <div className="sls-card-title-group">
                    <h3 className="sls-card-title">{customer.name}</h3>
                    <span className="sls-card-subtitle">{customer.customer_number}</span>
                </div>
                <CustomerStatusBadge status={customer.status} size="sm" />
            </div>

            <div className="sls-card-body">
                <div className="sls-card-row">
                    <Building2 size={14} className="sls-icon-muted" />
                    <span>{customer.company_name || "Individual"}</span>
                </div>
                <div className="sls-card-row">
                    <Mail size={14} className="sls-icon-muted" />
                    <span>{customer.email || "No email provided"}</span>
                </div>
                <div className="sls-card-row">
                    <Phone size={14} className="sls-icon-muted" />
                    <span>{customer.phone || "No phone provided"}</span>
                </div>
            </div>

            <div className="sls-card-footer">
                <div className="sls-card-meta">
                    <span className="sls-text-muted">Credit Used:</span>
                    <MoneyText value={customer.credit_used} currency={customer.currency} variant="muted" />
                </div>
                <CustomerBadge type={customer.customer_type} tier={customer.tier} />
            </div>

            <div className="sls-card-actions" onClick={(e) => e.stopPropagation()}>
                <SalesScopeGuard permissions={["sales.customer.edit"]}>
                    <button className="sls-btn-text" onClick={() => onEdit(customer.id)}>Edit</button>
                </SalesScopeGuard>
            </div>
        </div>
    );
};

export default CustomerCard;