// frontend/src/components/catalog/variants/VariantTable.tsx

import type { ProductVariant } from "@/types/catalog";
import { LifecycleBadge, PriceDisplay, SkuDisplay } from "../common";
import { Pencil, Trash2, Archive } from "lucide-react";

export interface VariantTableProps {
    variants: ProductVariant[];
    onEdit: (variant: ProductVariant) => void;
    onDelete: (variant: ProductVariant) => void;
    onArchive: (variant: ProductVariant) => void;
}

export const VariantTable = ({ variants, onEdit, onDelete, onArchive }: VariantTableProps) => {
    return (
        <div className="cat-table-wrapper">
            <table className="cat-table">
                <thead>
                    <tr>
                        <th>Variant Name</th>
                        <th>SKU</th>
                        <th>Product</th>
                        <th>Price</th>
                        <th>Status</th>
                        <th className="cat-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {variants.map((variant) => (
                        <tr key={variant.id}>
                            <td><div className="cat-table-primary">{variant.name}</div></td>
                            <td><SkuDisplay sku={variant.sku} /></td>
                            <td><span className="cat-text-muted">{variant.product_sku}</span></td>
                            <td><PriceDisplay amount={variant.sell_price} /></td>
                            <td><LifecycleBadge stage={variant.status} /></td>
                            <td>
                                <div className="cat-table-actions">
                                    <button className="cat-icon-btn" onClick={() => onEdit(variant)} title="Edit"><Pencil size={16} /></button>
                                    <button className="cat-icon-btn" onClick={() => onArchive(variant)} title="Archive"><Archive size={16} /></button>
                                    <button className="cat-icon-btn cat-text-danger" onClick={() => onDelete(variant)} title="Delete"><Trash2 size={16} /></button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default VariantTable;