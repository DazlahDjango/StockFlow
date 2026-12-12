// frontend/src/components/suppliers/notes/NoteDeleteDialog.tsx

import type { SupplierNoteListItem } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface NoteDeleteDialogProps {
    note: SupplierNoteListItem | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const NoteDeleteDialog = ({ note, isOpen, onClose, onConfirm, isLoading }: NoteDeleteDialogProps) => {
    if (!note) return null;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Delete Note"
            description={`Are you sure you want to delete "${note.title}"? This action cannot be undone.`}
            confirmLabel="Delete"
            isDestructive={true}
            isLoading={isLoading}
        />
    );
};

export default NoteDeleteDialog;