// frontend/src/pages/sales/CustomerDetailPage.tsx

import { useCallback, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useSalesContext } from "@/contexts/sales";
import { useCustomers, useCustomerContacts } from "@/hooks/sales";
import { SalesPageHeader, SalesSkeleton } from "@/components/sales/common";
import { CustomerDetail, CustomerContactList, CustomerContactCreateForm } from "@/components/sales/customers";
import { useState } from "react";

export const CustomerDetailPage = () => {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();
    const { tenantSlug } = useSalesContext();
    const { detail, detailLoading, fetchOne } = useCustomers(tenantSlug);
    const { items: contacts, loading: contactsLoading, fetchAll: fetchContacts, setPrimary, deactivate } = useCustomerContacts(tenantSlug);
    const [showContactForm, setShowContactForm] = useState(false);

    useEffect(() => {
        if (!id) return;
        fetchOne(id).catch(() => undefined);
        fetchContacts({ customer_id: id }).catch(() => undefined);
    }, [id, fetchOne, fetchContacts]);

    const handleRefreshContacts = useCallback(() => {
        if (id) fetchContacts({ customer_id: id }).catch(() => undefined);
        setShowContactForm(false);
    }, [id, fetchContacts]);

    if (detailLoading) return <SalesSkeleton variant="detail" />;
    if (!detail) return <div className="sls-text-muted">Customer not found.</div>;

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader
                title={detail.name}
                description={`Customer ${detail.customer_number}`}
                breadcrumbs={<button className="sls-btn-text" onClick={() => navigate("/sales/customers")}>← Back to Customers</button>}
                actions={<button className="sls-btn sls-btn-primary" onClick={() => navigate(`/sales/customers/${detail.id}/edit`)}>Edit</button>}
            />

            <CustomerDetail customer={detail} onEdit={() => navigate(`/sales/customers/${detail.id}/edit`)} onBack={() => navigate("/sales/customers")} />

            <div className="sls-card sls-mt-6">
                <div className="sls-flex sls-justify-between sls-items-center sls-mb-4">
                    <h3 className="sls-card-title">Contacts</h3>
                    <button className="sls-btn sls-btn-secondary sls-btn-sm" onClick={() => setShowContactForm(true)}>Add Contact</button>
                </div>

                {showContactForm ? (
                    <CustomerContactCreateForm
                        tenantSlug={tenantSlug}
                        customerId={detail.id}
                        onSuccess={handleRefreshContacts}
                        onCancel={() => setShowContactForm(false)}
                    />
                ) : (
                    <CustomerContactList
                        items={contacts}
                        isLoading={contactsLoading}
                        viewMode="table"
                        onEdit={(contactId) => console.log("edit contact", contactId)}
                        onSetPrimary={(contactId) => setPrimary(contactId).then(handleRefreshContacts)}
                        onDeactivate={(contactId) => deactivate(contactId).then(handleRefreshContacts)}
                    />
                )}
            </div>
        </div>
    );
};

export default CustomerDetailPage;