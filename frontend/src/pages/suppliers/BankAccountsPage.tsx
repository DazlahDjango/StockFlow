// frontend/src/pages/suppliers/BankAccountsPage.tsx

import { useState } from "react";
import { useParams } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierBankAccounts } from "@/hooks/suppliers";
import { BankAccountList, BankAccountCreateForm, BankAccountDeleteDialog } from "@/components/suppliers/bankAccounts";
import { SupplierBreadcrumbs } from "@/components/suppliers/common";
import type { SupplierBankAccountListItem } from "@/types/suppliers";

const BankAccountsPage = () => {
    const { id } = useParams<{ id: string }>();
    const tenantSlug = useTenantSlug() || "";
    const supplierId = Number(id);

    const { items, loading, create, remove, verify, setPrimary } = useSupplierBankAccounts(tenantSlug, supplierId);

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [deletingItem, setDeletingItem] = useState<SupplierBankAccountListItem | null>(null);

    return (
        <div className="sup-page">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: "Details", path: `/suppliers/${id}` },
                { label: "Bank Accounts" }
            ]} />
            <div className="sup-page__header">
                <h1 className="sup-page__title">Bank Accounts</h1>
                <button type="button" className="sup-btn sup-btn--primary" onClick={() => setIsCreateOpen(true)}>
                    Add Bank Account
                </button>
            </div>

            <BankAccountList
                accounts={items}
                loading={loading}
                onDelete={setDeletingItem}
                onVerify={(item) => verify(item.id)}
                onSetPrimary={(item) => setPrimary(item.id)}
                canReveal={true} // In real implementation, check permissions
            />

            {isCreateOpen && (
                <div className="sup-dialog-overlay">
                    <div className="sup-dialog">
                        <h3 className="sup-dialog__title">Add Bank Account</h3>
                        <BankAccountCreateForm
                            onSubmit={async (d) => { await create(d); setIsCreateOpen(false); }}
                            onCancel={() => setIsCreateOpen(false)}
                        />
                    </div>
                </div>
            )}

            <BankAccountDeleteDialog
                account={deletingItem}
                isOpen={!!deletingItem}
                onClose={() => setDeletingItem(null)}
                onConfirm={async () => {
                    await remove(deletingItem!.id);
                    setDeletingItem(null);
                }}
            />
        </div>
    );
};

export default BankAccountsPage;