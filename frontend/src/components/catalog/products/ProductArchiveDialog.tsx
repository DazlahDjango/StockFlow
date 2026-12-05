// frontend/src/components/catalog/products/ProductArchiveDialog.tsx

import { useState } from "react";
import { useProducts } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { Product } from "@/types/catalog";

export interface ProductArchiveDialogProps {
    tenantSlug: string;
    product: Product | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ProductArchiveDialog = ({ tenantSlug, product, isOpen, onClose, onSuccess }: ProductArchiveDialogProps) => {
    const { archive, archiveCascade, actioning } = useProducts(tenantSlug);
    const [cascade, setCascade] = useState(false);

    const handleConfirm = async () => {
        if (!product) return;
        try {
            if (cascade) {
                await archiveCascade(product.id);
            } else {
                await archive(product.id);
            }
            onSuccess();
            onClose();
        } catch (err) { }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Archive Product"
            description={`Are you sure you want to archive "${product?.name}"? It will be hidden from active lists but can be restored later.`}
            confirmLabel="Archive Product"
            isDestructive={false}
            isLoading={actioning}
            onConfirm={handleConfirm}
            onCancel={onClose}
        >
            <div className="cat-checkbox-group cat-mt-4">
                <label className="cat-checkbox-label">
                    <input type="checkbox" checked={cascade} onChange={(e) => setCascade(e.target.checked)} />
                    <span>Also archive all child variants</span>
                </label>
            </div>
        </CatalogConfirmDialog>
    );
};

export default ProductArchiveDialog;