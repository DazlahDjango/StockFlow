// frontend/src/components/catalog/images/ProductImageGallery.tsx

import type { ProductImage } from "@/types/catalog";
import { ProductImageCard } from "./ProductImageCard";
import { CatalogEmptyState } from "../common";
import { Image as ImageIcon } from "lucide-react";

export interface ProductImageGalleryProps {
    images: ProductImage[];
    onSetPrimary: (image: ProductImage) => void;
    onEdit: (image: ProductImage) => void;
    onDelete: (image: ProductImage) => void;
}

export const ProductImageGallery = ({ images, onSetPrimary, onEdit, onDelete }: ProductImageGalleryProps) => {
    if (!images || images.length === 0) {
        return (
            <CatalogEmptyState
                title="No images yet"
                description="Upload images to make your product more appealing."
                icon={<ImageIcon size={48} className="cat-text-muted" />}
            />
        );
    }

    return (
        <div className="cat-image-grid">
            {images.map((image) => (
                <ProductImageCard
                    key={image.id}
                    image={image}
                    onSetPrimary={onSetPrimary}
                    onEdit={onEdit}
                    onDelete={onDelete}
                />
            ))}
        </div>
    );
};

export default ProductImageGallery;