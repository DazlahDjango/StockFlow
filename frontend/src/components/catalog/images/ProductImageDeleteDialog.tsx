// frontend/src/components/catalog/images/ProductImageDeleteDialog.tsx

import { useProductImages } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { ProductImage } from "@/types/catalog";

export interface ProductImageDeleteDialogProps {
    tenantSlug: string;
    image: ProductImage | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ProductImageDeleteDialog = ({ tenantSlug, image, isOpen, onClose, onSuccess }: ProductImageDeleteDialogProps) => {
    const { remove, deleting } = useProductImages(tenantSlug);

    const handleConfirm = async () => {
        if (!image) return;
        try {
            await remove(image.id);
            onSuccess();
            onClose();
        } catch (err) { }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Delete Image"
            description="Are you sure you want to delete this image? This action cannot be undone."
            confirmLabel="Delete Image"
            isDestructive
            isLoading={deleting}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default ProductImageDeleteDialog;