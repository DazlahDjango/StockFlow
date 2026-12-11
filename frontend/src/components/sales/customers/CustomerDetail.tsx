// frontend/src/components/sales/customers/CustomerDetail.tsx

import { Mail, Phone, MapPin, Building2, User, CreditCard } from "lucide-react";
import { CustomerStatusBadge, MoneyText, CustomerBadge, SalesPageHeader } from "../common";
import type { Customer } from "@/types/sales";

interface CustomerDetailProps {
    customer: Customer;
    onEdit: () => void;
    onBack: () => void;
}

export const CustomerDetail = ({ customer, onEdit, onBack }: CustomerDetailProps) => {
    return (
        <div className="sls-customer-detail">
            <SalesPageHeader
                title={customer.name}
                description={`Customer ID: ${customer.customer_number}`}
                breadcrumbs={<button onClick={onBack} className="sls-btn-text">← Back to Customers</button>}
                actions={<button onClick={onEdit} className="sls-btn sls-btn-primary">Edit Profile</button>}
            />

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <div className="sls-card">
                    <h3 className="sls-card-title">Overview</h3>
                    <div className="sls-detail-list">
                        <div className="sls-detail-row">
                            <span className="sls-detail-label"><User size={16} /> Type</span>
                            <CustomerBadge type={customer.customer_type} tier={customer.tier} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label"><Building2 size={16} /> Company</span>
                            <span>{customer.company_name || "—"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label"><CreditCard size={16} /> Credit Limit</span>
                            <MoneyText value={customer.credit_limit} currency={customer.currency} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Credit Used</span>
                            <MoneyText value={customer.credit_used} currency={customer.currency} variant={parseFloat(customer.credit_used) > 0 ? "negative" : "muted"} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Status</span>
                            <CustomerStatusBadge status={customer.status} size="sm" />
                        </div>
                    </div>
                </div>

                <div className="sls-card">
                    <h3 className="sls-card-title">Contact Information</h3>
                    <div className="sls-detail-list">
                        <div className="sls-detail-row">
                            <span className="sls-detail-label"><Mail size={16} /> Email</span>
                            <span>{customer.email || "—"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label"><Phone size={16} /> Phone</span>
                            <span>{customer.phone || "—"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label"><MapPin size={16} /> Website</span>
                            <span>{customer.website || "—"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Payment Terms</span>
                            <span className="sls-capitalize">{customer.payment_terms}</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default CustomerDetail;