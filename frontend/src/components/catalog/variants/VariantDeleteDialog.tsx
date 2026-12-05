// frontend/src/components/catalog/variants/VariantDeleteDialog.tsx

import { useProductVariants } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { ProductVariant } from "@/types/catalog";

export interface VariantDeleteDialogProps {
    tenantSlug: string;
    variant: ProductVariant | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const VariantDeleteDialog = ({ tenantSlug, variant, isOpen, onClose, onSuccess }: VariantDeleteDialogProps) => {
    const { remove, deleting } = useProductVariants(tenantSlug);

    const handleConfirm = async () => {
        if (!variant) return;
        try {
            await remove(variant.id);
            onSuccess();
            onClose();
        } catch (err) { }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Delete Variant"
            description={`Are you sure you want to delete "${variant?.name}"? This action cannot be undone.`}
            confirmLabel="Delete Variant"
            isDestructive
            isLoading={deleting}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default VariantDeleteDialog;