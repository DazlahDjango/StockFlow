// frontend/src/components/catalog/variants/VariantArchiveDialog.tsx

import { useProductVariants } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { ProductVariant } from "@/types/catalog";

export interface VariantArchiveDialogProps {
    tenantSlug: string;
    variant: ProductVariant | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const VariantArchiveDialog = ({ tenantSlug, variant, isOpen, onClose, onSuccess }: VariantArchiveDialogProps) => {
    const { archive, actioning } = useProductVariants(tenantSlug);

    const handleConfirm = async () => {
        if (!variant) return;
        try {
            await archive(variant.id);
            onSuccess();
            onClose();
        } catch (err) { }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Archive Variant"
            description={`Are you sure you want to archive "${variant?.name}"? It will no longer be available for purchase.`}
            confirmLabel="Archive Variant"
            isDestructive={false}
            isLoading={actioning}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default VariantArchiveDialog;