// frontend/src/components/suppliers/documents/DocumentList.tsx

import type { SupplierDocumentListItem } from "@/types/suppliers";
import DocumentCard from "./DocumentCard";
import DocumentTable from "./DocumentTable";
import { SupplierEmptyState, SupplierLoadingSkeleton } from "../common";
import { LuFolderOpen } from "react-icons/lu";

interface DocumentListProps {
    documents: SupplierDocumentListItem[];
    viewMode?: "table" | "grid";
    loading?: boolean;
    onDelete?: (doc: SupplierDocumentListItem) => void;
    onDownload?: (doc: SupplierDocumentListItem) => void;
    onMenuClick?: (doc: SupplierDocumentListItem) => void;
    onUploadClick?: () => void;
}

const DocumentList = ({
    documents,
    viewMode = "table",
    loading = false,
    onDelete,
    onDownload,
    onMenuClick,
    onUploadClick
}: DocumentListProps) => {
    if (loading) {
        return <SupplierLoadingSkeleton type={viewMode === "table" ? "table" : "card"} rows={3} />;
    }

    if (documents.length === 0) {
        return (
            <SupplierEmptyState
                icon={<LuFolderOpen size={32} />}
                title="No documents"
                description="Upload contracts, tax certificates, and compliance documents for this supplier."
                action={
                    <button type="button" className="sup-btn sup-btn--primary" onClick={onUploadClick}>
                        Upload Document
                    </button>
                }
            />
        );
    }

    return (
        <div className="sup-list">
            {viewMode === "table" ? (
                <DocumentTable documents={documents} onDelete={onDelete} onDownload={onDownload} onMenuClick={onMenuClick} />
            ) : (
                <div className="sup-grid">
                    {documents.map((doc) => (
                        <DocumentCard key={doc.id} document={doc} onDownload={onDownload ? () => onDownload(doc) : undefined} />
                    ))}
                </div>
            )}
        </div>
    );
};

export default DocumentList;