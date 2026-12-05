// frontend/src/components/catalog/products/ProductTable.tsx

import type { Product } from "@/types/catalog";
import { CatalogStatusBadge, ProductTypeBadge, PriceDisplay, SkuDisplay } from "../common";
import { Eye, Pencil, Trash2 } from "lucide-react";

export interface ProductTableProps {
    products: Product[];
    onEdit: (product: Product) => void;
    onDelete: (product: Product) => void;
}

export const ProductTable = ({ products, onEdit, onDelete }: ProductTableProps) => {
    return (
        <div className="cat-table-wrapper">
            <table className="cat-table">
                <thead>
                    <tr>
                        <th>Product</th>
                        <th>SKU</th>
                        <th>Category</th>
                        <th>Type</th>
                        <th>Price</th>
                        <th>Status</th>
                        <th className="cat-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {products.map((product) => (
                        <tr key={product.id}>
                            <td><div className="cat-table-primary">{product.name}</div></td>
                            <td><SkuDisplay sku={product.sku} /></td>
                            <td>{product.category_name || "—"}</td>
                            <td><ProductTypeBadge type={product.product_type} /></td>
                            <td><PriceDisplay amount={product.sell_price} currency={product.currency} /></td>
                            <td><CatalogStatusBadge status={product.status} /></td>
                            <td>
                                <div className="cat-table-actions">
                                    <button className="cat-icon-btn" title="Edit" onClick={() => onEdit(product)}><Pencil size={16} /></button>
                                    <button className="cat-icon-btn cat-text-danger" title="Delete" onClick={() => onDelete(product)}><Trash2 size={16} /></button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default ProductTable;