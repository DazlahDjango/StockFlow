// frontend/src/pages/catalog/ProductImagesPage.tsx

import { useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useProductImages } from "@/hooks/catalog";
import {
    ProductImageGallery,
    ProductImageUploader,
    ProductImageEditForm,
    ProductImageDeleteDialog
} from "@/components/catalog/images";
import type { ProductImage } from "@/types/catalog";

export const ProductImagesPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { items, loading, fetchList, setPrimary } = useProductImages(tenantSlug);

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editingImage, setEditingImage] = useState<ProductImage | null>(null);
    const [deletingImage, setDeletingImage] = useState<ProductImage | null>(null);

    const handleUpload = (_files: File[]) => {
        // Here you'd typically convert files to base64 or upload to S3
        // and then call the create thunk. For now, we open the modal.
        setIsCreateOpen(true);
    };

    return (
        <main className="cat-page-container">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">Product Images</h1>
                    <p className="cat-text-secondary">Manage your media library.</p>
                </div>
            </header>

            <div className="cat-mb-6">
                <ProductImageUploader onFilesSelected={handleUpload} isUploading={false} />
            </div>

            {loading ? <div>Loading...</div> : (
                <ProductImageGallery
                    images={items}
                    onSetPrimary={(img) => setPrimary(img.id)}
                    onEdit={setEditingImage}
                    onDelete={setDeletingImage}
                />
            )}

            {/* Modals */}
            {isCreateOpen && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Add Image</h2>
                        {/* Note: Requires productId prop, usually passed via URL context or selector */}
                        <div className="cat-p-4">Please add images from a specific product page.</div>
                    </div>
                </div>
            )}

            {editingImage && (
                <div className="cat-modal-wrapper">
                    <div className="cat-modal">
                        <h2 className="cat-modal-title">Edit Image</h2>
                        <ProductImageEditForm
                            tenantSlug={tenantSlug}
                            image={editingImage}
                            onSuccess={() => { setEditingImage(null); fetchList(); }}
                            onCancel={() => setEditingImage(null)}
                        />
                    </div>
                </div>
            )}

            <ProductImageDeleteDialog tenantSlug={tenantSlug} image={deletingImage} isOpen={!!deletingImage} onClose={() => setDeletingImage(null)} onSuccess={() => fetchList()} />
        </main>
    );
};

export default ProductImagesPage;