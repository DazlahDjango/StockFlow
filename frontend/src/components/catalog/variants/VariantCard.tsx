// frontend/src/components/catalog/variants/VariantCard.tsx

import { useState } from "react";
import type { ProductVariant } from "@/types/catalog";
import { LifecycleBadge, PriceDisplay, SkuDisplay } from "../common";
import { Box, MoreVertical, Pencil, Trash2, Archive } from "lucide-react";

export interface VariantCardProps {
    variant: ProductVariant;
    onEdit: (variant: ProductVariant) => void;
    onDelete: (variant: ProductVariant) => void;
    onArchive: (variant: ProductVariant) => void;
}

export const VariantCard = ({ variant, onEdit, onDelete, onArchive }: VariantCardProps) => {
    const [showMenu, setShowMenu] = useState(false);

    return (
        <div className="cat-card">
            <div className="cat-card-header">
                <div className="cat-card-icon-wrapper">
                    <Box size={20} className="cat-text-primary" />
                </div>
                <div className="cat-card-title-group">
                    <h3 className="cat-card-title">{variant.name}</h3>
                    <SkuDisplay sku={variant.sku} />
                </div>
                <div className="cat-card-menu-container">
                    <button className="cat-icon-btn" onClick={() => setShowMenu(!showMenu)}>
                        <MoreVertical size={18} />
                    </button>
                    {showMenu && (
                        <div className="cat-dropdown-menu cat-dropdown-right">
                            <button onClick={() => { setShowMenu(false); onEdit(variant); }}><Pencil size={14} /> Edit</button>
                            <button onClick={() => { setShowMenu(false); onArchive(variant); }}><Archive size={14} /> Archive</button>
                            <button onClick={() => { setShowMenu(false); onDelete(variant); }} className="cat-text-danger"><Trash2 size={14} /> Delete</button>
                        </div>
                    )}
                </div>
            </div>

            <div className="cat-card-body">
                <LifecycleBadge stage={variant.status} />
                <PriceDisplay amount={variant.sell_price} />
            </div>

            <div className="cat-card-footer">
                <span className="cat-card-meta">Product: {variant.product_sku}</span>
            </div>
        </div>
    );
};

export default VariantCard;