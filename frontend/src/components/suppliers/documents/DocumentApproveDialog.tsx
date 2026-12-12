// frontend/src/components/suppliers/documents/DocumentApproveDialog.tsx

import type { SupplierDocument } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface DocumentApproveDialogProps {
    document: SupplierDocument | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const DocumentApproveDialog = ({ document, isOpen, onClose, onConfirm, isLoading }: DocumentApproveDialogProps) => {
    if (!document) return null;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Approve Document"
            description={`Are you sure you want to approve "${document.title}"? This will mark it as verified and active.`}
            confirmLabel="Approve"
            isDestructive={false}
            isLoading={isLoading}
        />
    );
};

export default DocumentApproveDialog;