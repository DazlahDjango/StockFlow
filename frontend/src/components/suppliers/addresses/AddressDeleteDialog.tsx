// frontend/src/components/suppliers/addresses/AddressDeleteDialog.tsx

import type { SupplierAddressListItem } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface AddressDeleteDialogProps {
    address: SupplierAddressListItem | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const AddressDeleteDialog = ({ address, isOpen, onClose, onConfirm, isLoading }: AddressDeleteDialogProps) => {
    if (!address) return null;

    const addressLabel = address.label || `${address.line1}, ${address.city}`;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Delete Address"
            description={`Are you sure you want to delete "${addressLabel}"? This action cannot be undone.`}
            confirmLabel="Delete"
            isDestructive={true}
            isLoading={isLoading}
        />
    );
};

export default AddressDeleteDialog;