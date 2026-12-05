// frontend/src/components/catalog/images/ProductImageCard.tsx

import { useState } from "react";
import type { ProductImage } from "@/types/catalog";
import { PrimaryImageBadge } from "./PrimaryImageBadge";
import { MoreVertical, Star, Pencil, Trash2 } from "lucide-react";

export interface ProductImageCardProps {
    image: ProductImage;
    onSetPrimary: (image: ProductImage) => void;
    onEdit: (image: ProductImage) => void;
    onDelete: (image: ProductImage) => void;
}

export const ProductImageCard = ({ image, onSetPrimary, onEdit, onDelete }: ProductImageCardProps) => {
    const [showMenu, setShowMenu] = useState(false);

    return (
        <div className="cat-image-card">
            <div className="cat-image-wrapper">
                <img src={image.url} alt={image.alt_text || "Product image"} className="cat-image-thumb" loading="lazy" />
                <PrimaryImageBadge isPrimary={image.is_primary} className="cat-image-badge" />

                <div className="cat-image-actions-overlay">
                    <div className="cat-image-menu-container">
                        <button className="cat-icon-btn cat-bg-glass" onClick={() => setShowMenu(!showMenu)}>
                            <MoreVertical size={18} />
                        </button>
                        {showMenu && (
                            <div className="cat-dropdown-menu cat-dropdown-right">
                                {!image.is_primary && (
                                    <button onClick={() => { setShowMenu(false); onSetPrimary(image); }}>
                                        <Star size={14} /> Set as Primary
                                    </button>
                                )}
                                <button onClick={() => { setShowMenu(false); onEdit(image); }}>
                                    <Pencil size={14} /> Edit
                                </button>
                                <button onClick={() => { setShowMenu(false); onDelete(image); }} className="cat-text-danger">
                                    <Trash2 size={14} /> Delete
                                </button>
                            </div>
                        )}
                    </div>
                </div>
            </div>
            <div className="cat-image-info">
                <span className="cat-image-role">{image.role}</span>
                <span className="cat-image-order">Order: {image.display_order}</span>
            </div>
        </div>
    );
};

export default ProductImageCard;