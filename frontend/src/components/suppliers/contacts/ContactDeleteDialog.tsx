// frontend/src/components/suppliers/contacts/ContactDeleteDialog.tsx

import type { SupplierContactListItem } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface ContactDeleteDialogProps {
    contact: SupplierContactListItem | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const ContactDeleteDialog = ({ contact, isOpen, onClose, onConfirm, isLoading }: ContactDeleteDialogProps) => {
    if (!contact) return null;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Delete Contact"
            description={`Are you sure you want to delete ${contact.name}? This action cannot be undone.`}
            confirmLabel="Delete"
            isDestructive={true}
            isLoading={isLoading}
        />
    );
};

export default ContactDeleteDialog;