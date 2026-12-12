// frontend/src/pages/suppliers/NotesPage.tsx

import { useState } from "react";
import { useParams } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierNotes } from "@/hooks/suppliers";
import { NoteList, NoteCreateForm, NoteEditForm, NoteDeleteDialog } from "@/components/suppliers/notes";
import { SupplierBreadcrumbs } from "@/components/suppliers/common";
import type { SupplierNoteListItem } from "@/types/suppliers";

const NotesPage = () => {
    const { id } = useParams<{ id: string }>();
    const tenantSlug = useTenantSlug() || "";
    const supplierId = Number(id);

    const { items, loading, create, update, remove } = useSupplierNotes(tenantSlug, supplierId);

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editingItem, setEditingItem] = useState<SupplierNoteListItem | null>(null);
    const [deletingItem, setDeletingItem] = useState<SupplierNoteListItem | null>(null);

    return (
        <div className="sup-page">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: "Details", path: `/suppliers/${id}` },
                { label: "Notes" }
            ]} />
            <div className="sup-page__header">
                <h1 className="sup-page__title">Internal Notes</h1>
                <button type="button" className="sup-btn sup-btn--primary" onClick={() => setIsCreateOpen(true)}>
                    Add Note
                </button>
            </div>

            <NoteList
                notes={items}
                loading={loading}
                onEdit={setEditingItem}
                onDelete={setDeletingItem}
            />

            {isCreateOpen && (
                <div className="sup-dialog-overlay">
                    <div className="sup-dialog">
                        <h3 className="sup-dialog__title">Add Note</h3>
                        <NoteCreateForm
                            onSubmit={async (d) => { await create(d); setIsCreateOpen(false); }}
                            onCancel={() => setIsCreateOpen(false)}
                        />
                    </div>
                </div>
            )}

            {editingItem && (
                <div className="sup-dialog-overlay">
                    <div className="sup-dialog">
                        <h3 className="sup-dialog__title">Edit Note</h3>
                        <NoteEditForm
                            initialData={editingItem as any}
                            onSubmit={async (d) => { await update(editingItem.id, d); setEditingItem(null); }}
                            onCancel={() => setEditingItem(null)}
                        />
                    </div>
                </div>
            )}

            <NoteDeleteDialog
                note={deletingItem}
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

export default NotesPage;