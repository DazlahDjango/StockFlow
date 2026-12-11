// frontend/src/pages/sales/NotesPage.tsx

import { useEffect, useState } from "react";
import { useSalesContext } from "@/contexts/sales";
import { useSalesNotes } from "@/hooks/sales";
import { SalesPageHeader, SalesDrawer } from "@/components/sales/common";
import { NoteList, NoteCreateForm, NoteEditForm, NoteDeleteDialog } from "@/components/sales/notes";

export const NotesPage = () => {
    const { tenantSlug } = useSalesContext();
    const { items, loading, fetchAll, pin, unpin } = useSalesNotes(tenantSlug);
    const [createOpen, setCreateOpen] = useState(false);
    const [editId, setEditId] = useState<string | null>(null);
    const [deleteId, setDeleteId] = useState<string | null>(null);

    useEffect(() => { fetchAll({}).catch(() => undefined); }, [fetchAll]);

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title="Notes" description="Internal notes and follow-ups across sales activity" actions={<button className="sls-btn sls-btn-primary" onClick={() => setCreateOpen(true)}>New Note</button>} />
            <NoteList
                items={items}
                isLoading={loading}
                onEdit={(id) => setEditId(id)}
                onDelete={(id) => setDeleteId(id)}
                onPinToggle={(id, isPinned) => (isPinned ? pin(id) : unpin(id)).then(() => fetchAll({}))}
            />
            <SalesDrawer isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Create Note">
                <NoteCreateForm tenantSlug={tenantSlug} onSuccess={() => { setCreateOpen(false); fetchAll({}).catch(() => undefined); }} onCancel={() => setCreateOpen(false)} />
            </SalesDrawer>
            <SalesDrawer isOpen={!!editId} onClose={() => setEditId(null)} title="Edit Note">
                {editId && <NoteEditForm tenantSlug={tenantSlug} note={items.find((n) => n.id === editId) as never} onSuccess={() => { setEditId(null); fetchAll({}).catch(() => undefined); }} onCancel={() => setEditId(null)} />}
            </SalesDrawer>
            {deleteId && <NoteDeleteDialog tenantSlug={tenantSlug} noteId={deleteId} isOpen onClose={() => setDeleteId(null)} onSuccess={() => { setDeleteId(null); fetchAll({}).catch(() => undefined); }} />}
        </div>
    );
};

export default NotesPage;