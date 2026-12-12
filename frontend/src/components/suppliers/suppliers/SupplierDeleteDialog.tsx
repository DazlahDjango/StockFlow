// frontend/src/components/suppliers/suppliers/SupplierDeleteDialog.tsx

import type { SupplierListItem } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface SupplierDeleteDialogProps {
    supplier: SupplierListItem | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const SupplierDeleteDialog = ({ supplier, isOpen, onClose, onConfirm, isLoading }: SupplierDeleteDialogProps) => {
    if (!supplier) return null;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Delete Supplier"
            description={`Are you sure you want to delete ${supplier.name}? This action cannot be undone.`}
            confirmLabel="Delete"
            isDestructive={true}
            isLoading={isLoading}
        />
    );
};

export default SupplierDeleteDialog;