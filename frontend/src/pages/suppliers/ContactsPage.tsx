// frontend/src/pages/suppliers/ContactsPage.tsx

import { useState } from "react";
import { useParams } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierContacts } from "@/hooks/suppliers";
import { ContactList, ContactCreateForm, ContactEditForm, ContactDeleteDialog } from "@/components/suppliers/contacts";
import { SupplierBreadcrumbs } from "@/components/suppliers/common";
import type { SupplierContactListItem, SupplierContactCreatePayload, SupplierContactUpdatePayload } from "@/types/suppliers";

const ContactsPage = () => {
    const { id } = useParams<{ id: string }>();
    const tenantSlug = useTenantSlug() || "";
    const supplierId = Number(id);

    const { items, loading, create, update, remove } = useSupplierContacts(tenantSlug, supplierId);

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editingItem, setEditingItem] = useState<SupplierContactListItem | null>(null);
    const [deletingItem, setDeletingItem] = useState<SupplierContactListItem | null>(null);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const handleCreate = async (payload: SupplierContactCreatePayload) => {
        setIsSubmitting(true);
        try {
            await create(payload);
            setIsCreateOpen(false);
        } finally {
            setIsSubmitting(false);
        }
    };

    const handleEdit = async (payload: SupplierContactUpdatePayload) => {
        if (!editingItem) return;
        setIsSubmitting(true);
        try {
            await update(editingItem.id, payload);
            setEditingItem(null);
        } finally {
            setIsSubmitting(false);
        }
    };

    const handleDelete = async () => {
        if (!deletingItem) return;
        await remove(deletingItem.id);
        setDeletingItem(null);
    };

    return (
        <div className="sup-page">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: "Details", path: `/suppliers/${id}` },
                { label: "Contacts" }
            ]} />
            <div className="sup-page__header">
                <h1 className="sup-page__title">Supplier Contacts</h1>
                <button type="button" className="sup-btn sup-btn--primary" onClick={() => setIsCreateOpen(true)}>
                    Add Contact
                </button>
            </div>

            <ContactList
                contacts={items}
                loading={loading}
                onEdit={setEditingItem}
                onDelete={setDeletingItem}
            />

            {isCreateOpen && (
                <div className="sup-dialog-overlay">
                    <div className="sup-dialog">
                        <h3 className="sup-dialog__title">Add Contact</h3>
                        <ContactCreateForm
                            onSubmit={handleCreate}
                            onCancel={() => setIsCreateOpen(false)}
                            isSubmitting={isSubmitting}
                        />
                    </div>
                </div>
            )}

            {editingItem && (
                <div className="sup-dialog-overlay">
                    <div className="sup-dialog">
                        <h3 className="sup-dialog__title">Edit Contact</h3>
                        <ContactEditForm
                            initialData={editingItem as any}
                            onSubmit={handleEdit}
                            onCancel={() => setEditingItem(null)}
                            isSubmitting={isSubmitting}
                        />
                    </div>
                </div>
            )}

            <ContactDeleteDialog
                contact={deletingItem}
                isOpen={!!deletingItem}
                onClose={() => setDeletingItem(null)}
                onConfirm={handleDelete}
            />
        </div>
    );
};

export default ContactsPage;