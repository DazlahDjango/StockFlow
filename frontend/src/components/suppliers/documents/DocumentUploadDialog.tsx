// frontend/src/components/suppliers/documents/DocumentUploadDialog.tsx

import { useState, useRef } from "react";
import type { SupplierDocumentCreatePayload, SupplierDocumentType } from "@/types/suppliers";
import { LuUpload, LuX, LuFile } from "react-icons/lu";

interface DocumentUploadDialogProps {
    isOpen: boolean;
    onClose: () => void;
    onUpload: (payload: SupplierDocumentCreatePayload) => void;
    isUploading?: boolean;
}

const DOCUMENT_TYPES: { value: SupplierDocumentType; label: string }[] = [
    { value: "contract", label: "Contract" },
    { value: "tax_certificate", label: "Tax Certificate" },
    { value: "registration", label: "Registration" },
    { value: "insurance", label: "Insurance" },
    { value: "compliance", label: "Compliance" },
    { value: "bank_letter", label: "Bank Letter" },
    { value: "price_list", label: "Price List" },
    { value: "other", label: "Other" },
];

const DocumentUploadDialog = ({ isOpen, onClose, onUpload, isUploading }: DocumentUploadDialogProps) => {
    const [file, setFile] = useState<File | null>(null);
    const [title, setTitle] = useState("");
    const [docType, setDocType] = useState<SupplierDocumentType>("contract");
    const [expiresAt, setExpiresAt] = useState("");
    const fileInputRef = useRef<HTMLInputElement>(null);

    if (!isOpen) return null;

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (!file || !title) return;
        onUpload({
            title,
            document_type: docType,
            file,
            expires_at: expiresAt || null,
        });
    };

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog sup-dialog--lg">
                <h3 className="sup-dialog__title">Upload Document</h3>

                <form className="sup-form" onSubmit={handleSubmit}>
                    <div className="sup-form__group">
                        <label>Document File *</label>
                        <div className="sup-file-upload" onClick={() => fileInputRef.current?.click()}>
                            <input
                                type="file"
                                ref={fileInputRef}
                                className="sup-hidden"
                                onChange={(e) => {
                                    const selected = e.target.files?.[0];
                                    if (selected) {
                                        setFile(selected);
                                        if (!title) {
                                            setTitle(selected.name.split(".")[0] || "");
                                        }
                                    }
                                }}
                            />
                            {file ? (
                                <div className="sup-flex-align-center sup-gap-2 sup-text-primary">
                                    <LuFile size={20} />
                                    <span>{file.name}</span>
                                </div>
                            ) : (
                                <div className="sup-flex-column-align-center sup-text-muted">
                                    <LuUpload size={24} className="sup-mb-2" />
                                    <span>Click to browse or drag and drop</span>
                                    <span className="sup-text-sm">PDF, PNG, JPG up to 25MB</span>
                                </div>
                            )}
                        </div>
                    </div>

                    <div className="sup-form__row">
                        <div className="sup-form__group">
                            <label>Title *</label>
                            <input type="text" required value={title} onChange={(e) => setTitle(e.target.value)} className="sup-input" />
                        </div>
                        <div className="sup-form__group">
                            <label>Type</label>
                            <select value={docType} onChange={(e) => setDocType(e.target.value as SupplierDocumentType)} className="sup-input">
                                {DOCUMENT_TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
                            </select>
                        </div>
                    </div>

                    <div className="sup-form__group">
                        <label>Expiry Date</label>
                        <input type="date" value={expiresAt} onChange={(e) => setExpiresAt(e.target.value)} className="sup-input" />
                    </div>

                    <div className="sup-dialog__actions">
                        <button type="button" className="sup-btn sup-btn--secondary" onClick={onClose} disabled={isUploading}>
                            <LuX size={16} /> Cancel
                        </button>
                        <button type="submit" className="sup-btn sup-btn--primary" disabled={!file || !title || isUploading}>
                            <LuUpload size={16} /> {isUploading ? "Uploading..." : "Upload Document"}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default DocumentUploadDialog;