// frontend/src/components/sales/notes/NoteDeleteDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useSalesNotes } from "@/hooks/sales";

interface NoteDeleteDialogProps {
    tenantSlug: string;
    noteId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const NoteDeleteDialog = ({ tenantSlug, noteId, isOpen, onClose, onSuccess }: NoteDeleteDialogProps) => {
    const { remove } = useSalesNotes(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await remove(noteId);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Delete Note" description="Are you sure you want to permanently delete this note?" confirmLabel="Delete" variant="danger" isLoading={isLoading} />
    );
};

export default NoteDeleteDialog;