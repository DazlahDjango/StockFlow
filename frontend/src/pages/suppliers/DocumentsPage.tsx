// frontend/src/pages/suppliers/DocumentsPage.tsx

import { useState } from "react";
import { useParams } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierDocuments } from "@/hooks/suppliers";
import { DocumentList, DocumentUploadDialog, DocumentDeleteDialog } from "@/components/suppliers/documents";
import { SupplierBreadcrumbs } from "@/components/suppliers/common";
import type { SupplierDocumentListItem } from "@/types/suppliers";

const DocumentsPage = () => {
    const { id } = useParams<{ id: string }>();
    const tenantSlug = useTenantSlug() || "";
    const supplierId = Number(id);

    const { items, loading, create, remove } = useSupplierDocuments(tenantSlug, supplierId);

    const [isUploadOpen, setIsUploadOpen] = useState(false);
    const [deletingItem, setDeletingItem] = useState<SupplierDocumentListItem | null>(null);

    return (
        <div className="sup-page">
            <SupplierBreadcrumbs items={[
                { label: "Suppliers", path: "/suppliers" },
                { label: "Details", path: `/suppliers/${id}` },
                { label: "Documents" }
            ]} />
            <div className="sup-page__header">
                <h1 className="sup-page__title">Supplier Documents</h1>
                <button type="button" className="sup-btn sup-btn--primary" onClick={() => setIsUploadOpen(true)}>
                    Upload Document
                </button>
            </div>

            <DocumentList
                documents={items}
                loading={loading}
                onDelete={setDeletingItem}
                onMenuClick={(_doc) => {
                    // In a real scenario, this could open the Sensitive Actions Menu
                }}
            />

            <DocumentUploadDialog
                isOpen={isUploadOpen}
                onClose={() => setIsUploadOpen(false)}
                onUpload={async (payload) => {
                    await create(payload);
                    setIsUploadOpen(false);
                }}
            />

            <DocumentDeleteDialog
                document={deletingItem}
                isOpen={!!deletingItem}
                onClose={() => setDeletingItem(null)}
                onConfirm={async () => {
                    await remove(deletingItem!.id);
                    setDeletingItem(null);
                }}
            />
        </div>
    );
};

export default DocumentsPage;