// frontend/src/components/suppliers/documents/DocumentTable.tsx

import type { SupplierDocumentListItem } from "@/types/suppliers";
import DocumentStatusBadge from "./DocumentStatusBadge";
import DocumentTypeBadge from "./DocumentTypeBadge";
import DocumentVersionBadge from "./DocumentVersionBadge";
import DocumentExpiryBadge from "./DocumentExpiryBadge";
import { formatFileSize, formatSupplierDate } from "@/utils/suppliers";
import { LuDownload, LuTrash2, LuEllipsisVertical } from "react-icons/lu";

interface DocumentTableProps {
    documents: SupplierDocumentListItem[];
    onDelete?: (doc: SupplierDocumentListItem) => void;
    onDownload?: (doc: SupplierDocumentListItem) => void;
    onMenuClick?: (doc: SupplierDocumentListItem) => void;
}

const DocumentTable = ({ documents, onDelete, onDownload, onMenuClick }: DocumentTableProps) => {
    return (
        <div className="sup-table-wrapper">
            <table className="sup-table">
                <thead>
                    <tr>
                        <th>Document Name</th>
                        <th>Type</th>
                        <th>Status</th>
                        <th>Expiry</th>
                        <th>Size</th>
                        <th>Uploaded</th>
                        <th className="sup-text-right">Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {documents.map((doc) => (
                        <tr key={doc.id}>
                            <td>
                                <div className="sup-table__identity">
                                    <div className="sup-flex-align-center sup-gap-2">
                                        <span className="sup-table__name">{doc.title}</span>
                                        <DocumentVersionBadge version={doc.version} />
                                    </div>
                                    <span className="sup-text-muted sup-text-sm">{doc.file_name}</span>
                                </div>
                            </td>
                            <td><DocumentTypeBadge type={doc.document_type} /></td>
                            <td><DocumentStatusBadge status={doc.status} /></td>
                            <td><DocumentExpiryBadge expiresAt={doc.expires_at} /></td>
                            <td className="sup-text-muted">{formatFileSize(doc.size_bytes)}</td>
                            <td className="sup-text-muted">{formatSupplierDate(doc.created_at)}</td>
                            <td className="sup-text-right">
                                <div className="sup-table__actions">
                                    {onDownload && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onDownload(doc)} title="Download">
                                            <LuDownload size={16} />
                                        </button>
                                    )}
                                    {onDelete && (
                                        <button type="button" className="sup-icon-btn sup-text-danger" onClick={() => onDelete(doc)} title="Delete">
                                            <LuTrash2 size={16} />
                                        </button>
                                    )}
                                    {onMenuClick && (
                                        <button type="button" className="sup-icon-btn" onClick={() => onMenuClick(doc)} title="More actions">
                                            <LuEllipsisVertical size={16} />
                                        </button>
                                    )}
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default DocumentTable;