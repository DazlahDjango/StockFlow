// frontend/src/pages/suppliers/AddressesPage.tsx

import { useState } from "react";
import { useParams } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierAddresses } from "@/hooks/suppliers";
import { AddressList, AddressCreateForm, AddressEditForm, AddressDeleteDialog } from "@/components/suppliers/addresses";
import { SupplierBreadcrumbs } from "@/components/suppliers/common";
import type { SupplierAddressListItem } from "@/types/suppliers";

const AddressesPage = () => {
    const { id } = useParams<{ id: string }>();
    const tenantSlug = useTenantSlug() || "";
    const supplierId = Number(id);

    const { items, loading, create, update, remove, setDefault } = useSupplierAddresses(tenantSlug, supplierId);

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editingItem, setEditingItem] = useState<SupplierAddressListItem | null>(null);
    const [deletingItem, setDeletingItem] = useState<SupplierAddressListItem | null>(null);

    return (
        <div className="sup-page">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: "Details", path: `/suppliers/${id}` },
                { label: "Addresses" }
            ]} />
            <div className="sup-page__header">
                <h1 className="sup-page__title">Supplier Addresses</h1>
                <button type="button" className="sup-btn sup-btn--primary" onClick={() => setIsCreateOpen(true)}>
                    Add Address
                </button>
            </div>

            <AddressList
                addresses={items}
                loading={loading}
                onEdit={setEditingItem}
                onDelete={setDeletingItem}
                onSetDefault={(item) => setDefault(item.id)}
            />

            {isCreateOpen && (
                <div className="sup-dialog-overlay">
                    <div className="sup-dialog">
                        <h3 className="sup-dialog__title">Add Address</h3>
                        <AddressCreateForm
                            onSubmit={async (d) => { await create(d); setIsCreateOpen(false); }}
                            onCancel={() => setIsCreateOpen(false)}
                        />
                    </div>
                </div>
            )}

            {editingItem && (
                <div className="sup-dialog-overlay">
                    <div className="sup-dialog">
                        <h3 className="sup-dialog__title">Edit Address</h3>
                        <AddressEditForm
                            initialData={editingItem as any}
                            onSubmit={async (d) => { await update(editingItem.id, d); setEditingItem(null); }}
                            onCancel={() => setEditingItem(null)}
                        />
                    </div>
                </div>
            )}

            <AddressDeleteDialog
                address={deletingItem}
                isOpen={!!deletingItem}
                onClose={() => setDeletingItem(null)}
                onConfirm={async () => { await remove(deletingItem!.id); setDeletingItem(null); }}
            />
        </div>
    );
};

export default AddressesPage;