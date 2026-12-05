// frontend/src/components/catalog/products/ProductDiscontinueDialog.tsx

import { useProducts } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { Product } from "@/types/catalog";

export interface ProductDiscontinueDialogProps {
    tenantSlug: string;
    product: Product | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ProductDiscontinueDialog = ({ tenantSlug, product, isOpen, onClose, onSuccess }: ProductDiscontinueDialogProps) => {
    const { discontinue, actioning } = useProducts(tenantSlug);

    const handleConfirm = async () => {
        if (!product) return;
        try {
            await discontinue(product.id);
            onSuccess();
            onClose();
        } catch (err) { }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Discontinue Product"
            description={`Are you sure you want to discontinue "${product?.name}"? It will no longer be purchasable or sellable.`}
            confirmLabel="Discontinue"
            isDestructive
            isLoading={actioning}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default ProductDiscontinueDialog;