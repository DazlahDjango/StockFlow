// frontend/src/components/sales/notes/NoteList.tsx

import { NoteCard } from "./NoteCard";
import { SalesEmptyState, SalesSkeleton } from "../common";
import type { SalesNoteListItem } from "@/types/sales";

interface NoteListProps {
    items: SalesNoteListItem[];
    isLoading: boolean;
    onEdit: (id: string) => void;
    onDelete: (id: string) => void;
    onPinToggle: (id: string, isPinned: boolean) => void;
    emptyAction?: React.ReactNode;
}

export const NoteList = ({ items, isLoading, onEdit, onDelete, onPinToggle, emptyAction }: NoteListProps) => {
    if (isLoading) return <SalesSkeleton variant="card" count={3} />;
    if (items.length === 0) return <SalesEmptyState title="No notes" description="Add a note to this record." action={emptyAction} />;

    return (
        <div className="sls-grid sls-grid-cols-2">
            {items.map((n) => (
                <NoteCard key={n.id} note={n} onEdit={onEdit} onDelete={onDelete} onPinToggle={onPinToggle} />
            ))}
        </div>
    );
};

export default NoteList;