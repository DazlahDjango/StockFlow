// frontend/src/components/suppliers/documents/DocumentCard.tsx

import type { SupplierDocumentListItem } from "@/types/suppliers";
import DocumentStatusBadge from "./DocumentStatusBadge";
import DocumentTypeBadge from "./DocumentTypeBadge";
import DocumentVersionBadge from "./DocumentVersionBadge";
import DocumentExpiryBadge from "./DocumentExpiryBadge";
import { formatFileSize } from "@/utils/suppliers";
import { LuFileText, LuDownload } from "react-icons/lu";

interface DocumentCardProps {
    document: SupplierDocumentListItem;
    onClick?: () => void;
    onDownload?: () => void;
}

const DocumentCard = ({ document, onClick, onDownload }: DocumentCardProps) => {
    return (
        <div className={`sup-card sup-card--compact ${onClick ? "sup-card--interactive" : ""}`} onClick={onClick}>
            <div className="sup-card__header">
                <div className="sup-card__title-group">
                    <div className="sup-flex-align-center sup-gap-2">
                        <LuFileText size={16} className="sup-text-primary" />
                        <span className="sup-card__title sup-text-truncate">{document.title}</span>
                    </div>
                    <div className="sup-flex-align-center sup-gap-2 sup-mt-2">
                        <DocumentTypeBadge type={document.document_type} />
                        <DocumentVersionBadge version={document.version} />
                    </div>
                </div>
                <DocumentStatusBadge status={document.status} />
            </div>

            <div className="sup-card__footer">
                <div className="sup-flex-align-center sup-gap-2 sup-text-sm sup-text-muted">
                    <span>{formatFileSize(document.size_bytes)}</span>
                    <span>•</span>
                    <span className="sup-uppercase">{document.file_extension}</span>
                </div>
                <div className="sup-flex-align-center sup-gap-2">
                    <DocumentExpiryBadge expiresAt={document.expires_at} />
                    {onDownload && (
                        <button type="button" className="sup-icon-btn" onClick={(e) => { e.stopPropagation(); onDownload(); }} title="Download">
                            <LuDownload size={16} />
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
};

export default DocumentCard;