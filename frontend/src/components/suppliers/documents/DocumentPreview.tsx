// frontend/src/components/suppliers/documents/DocumentPreview.tsx

import { useState } from "react";
import type { SupplierDocument } from "@/types/suppliers";
import { documentIsPreviewable } from "@/utils/suppliers";
import { LuFile, LuDownload, LuExternalLink } from "react-icons/lu";

interface DocumentPreviewProps {
    document: SupplierDocument;
    downloadUrl?: string;
    onDownload?: () => void;
}

const DocumentPreview = ({ document, downloadUrl, onDownload }: DocumentPreviewProps) => {
    const [isExpanded, setIsExpanded] = useState(false);
    const canPreview = documentIsPreviewable(document.mime_type);

    return (
        <div className="sup-document-preview">
            <div className="sup-document-preview__header">
                <div className="sup-flex-align-center sup-gap-2">
                    <LuFile size={20} className="sup-text-primary" />
                    <span className="sup-font-medium">{document.title}</span>
                </div>
                <div className="sup-flex-align-center sup-gap-2">
                    {onDownload && (
                        <button type="button" className="sup-btn sup-btn--secondary sup-btn--sm" onClick={onDownload}>
                            <LuDownload size={14} /> Download
                        </button>
                    )}
                    {downloadUrl && (
                        <a href={downloadUrl} target="_blank" rel="noreferrer" className="sup-btn sup-btn--secondary sup-btn--sm">
                            <LuExternalLink size={14} /> Open
                        </a>
                    )}
                </div>
            </div>

            {canPreview ? (
                <div className={`sup-document-preview__body ${isExpanded ? "sup-document-preview__body--expanded" : ""}`}>
                    {document.mime_type.startsWith("image/") && downloadUrl ? (
                        <img src={downloadUrl} alt={document.title} className="sup-document-preview__image" />
                    ) : (
                        <div className="sup-document-preview__placeholder">
                            <LuFile size={48} className="sup-text-muted" />
                            <p>Click Open to view this document.</p>
                        </div>
                    )}
                    <button
                        type="button"
                        className="sup-btn sup-btn--ghost sup-btn--sm sup-mt-2"
                        onClick={() => setIsExpanded(!isExpanded)}
                    >
                        {isExpanded ? "Show less" : "Show more"}
                    </button>
                </div>
            ) : (
                <div className="sup-document-preview__placeholder">
                    <LuFile size={48} className="sup-text-muted" />
                    <p>Preview not available for this file type.</p>
                </div>
            )}
        </div>
    );
};

export default DocumentPreview;