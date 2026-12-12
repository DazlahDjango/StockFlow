// frontend/src/components/suppliers/notes/NoteList.tsx

import type { SupplierNoteListItem } from "@/types/suppliers";
import NoteCard from "./NoteCard";
import { SupplierEmptyState, SupplierLoadingSkeleton } from "../common";
import { LuStickyNote } from "react-icons/lu";

interface NoteListProps {
    notes: SupplierNoteListItem[];
    loading?: boolean;
    onEdit?: (note: SupplierNoteListItem) => void;
    onDelete?: (note: SupplierNoteListItem) => void;
    onCreateClick?: () => void;
}

const NoteList = ({
    notes,
    loading = false,
    onEdit,
    onDelete,
    onCreateClick
}: NoteListProps) => {
    if (loading) {
        return <SupplierLoadingSkeleton type="card" rows={2} />;
    }

    if (notes.length === 0) {
        return (
            <SupplierEmptyState
                icon={<LuStickyNote size={32} />}
                title="No notes"
                description="Keep track of important information about this supplier."
                action={
                    <button type="button" className="sup-btn sup-btn--primary" onClick={onCreateClick}>
                        Add Note
                    </button>
                }
            />
        );
    }

    return (
        <div className="sup-grid sup-grid--notes">
            {notes.map((note) => (
                <NoteCard
                    key={note.id}
                    note={note}
                    onEdit={onEdit ? () => onEdit(note) : undefined}
                    onDelete={onDelete ? () => onDelete(note) : undefined}
                />
            ))}
        </div>
    );
};

export default NoteList;