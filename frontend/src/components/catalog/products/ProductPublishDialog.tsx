// frontend/src/components/catalog/products/ProductPublishDialog.tsx

import { useProducts } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { Product } from "@/types/catalog";

export interface ProductPublishDialogProps {
    tenantSlug: string;
    product: Product | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ProductPublishDialog = ({ tenantSlug, product, isOpen, onClose, onSuccess }: ProductPublishDialogProps) => {
    const { publish, actioning } = useProducts(tenantSlug);

    const handleConfirm = async () => {
        if (!product) return;
        try {
            await publish(product.id);
            onSuccess();
            onClose();
        } catch (err) { }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Publish Product"
            description={`Are you sure you want to publish "${product?.name}"? It will become available for sale.`}
            confirmLabel="Publish Product"
            isDestructive={false}
            isLoading={actioning}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default ProductPublishDialog;