// frontend/src/components/catalog/products/ProductDeleteDialog.tsx

import { useProducts } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { Product } from "@/types/catalog";

export interface ProductDeleteDialogProps {
    tenantSlug: string;
    product: Product | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ProductDeleteDialog = ({ tenantSlug, product, isOpen, onClose, onSuccess }: ProductDeleteDialogProps) => {
    const { remove, deleting } = useProducts(tenantSlug);

    const handleConfirm = async () => {
        if (!product) return;
        try {
            await remove(product.id);
            onSuccess();
            onClose();
        } catch (err) { }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Delete Product"
            description={`Are you sure you want to delete "${product?.name}"? This action cannot be undone.`}
            confirmLabel="Delete Product"
            isDestructive
            isLoading={deleting}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default ProductDeleteDialog;