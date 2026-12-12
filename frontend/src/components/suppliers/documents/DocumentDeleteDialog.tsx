// frontend/src/components/suppliers/documents/DocumentDeleteDialog.tsx

import type { SupplierDocumentListItem } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface DocumentDeleteDialogProps {
    document: SupplierDocumentListItem | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const DocumentDeleteDialog = ({ document, isOpen, onClose, onConfirm, isLoading }: DocumentDeleteDialogProps) => {
    if (!document) return null;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Delete Document"
            description={`Are you sure you want to delete "${document.title}"? This action cannot be undone.`}
            confirmLabel="Delete"
            isDestructive={true}
            isLoading={isLoading}
        />
    );
};

export default DocumentDeleteDialog;