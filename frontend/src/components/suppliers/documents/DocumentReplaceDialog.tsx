// frontend/src/components/suppliers/documents/DocumentReplaceDialog.tsx

import { useState, useRef } from "react";
import type { SupplierDocument, SupplierDocumentReplacePayload } from "@/types/suppliers";
import { LuUpload, LuX, LuFile, LuRefreshCw } from "react-icons/lu";

interface DocumentReplaceDialogProps {
    document: SupplierDocument | null;
    isOpen: boolean;
    onClose: () => void;
    onReplace: (payload: SupplierDocumentReplacePayload) => void;
    isReplacing?: boolean;
}

const DocumentReplaceDialog = ({ document, isOpen, onClose, onReplace, isReplacing }: DocumentReplaceDialogProps) => {
    const [file, setFile] = useState<File | null>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);

    if (!isOpen || !document) return null;

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (!file) return;
        onReplace({
            file,
            title: document.title,
            document_type: document.document_type,
        });
    };

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog">
                <h3 className="sup-dialog__title">Replace Document</h3>
                <p className="sup-dialog__desc">
                    Uploading a new file will create version v{document.version + 1} and archive the current version.
                </p>

                <form className="sup-form" onSubmit={handleSubmit}>
                    <div className="sup-form__group">
                        <label>New Document File *</label>
                        <div className="sup-file-upload" onClick={() => fileInputRef.current?.click()}>
                            <input
                                type="file"
                                ref={fileInputRef}
                                className="sup-hidden"
                                onChange={(e) => {
                                    const selected = e.target.files?.[0];
                                    if (selected) setFile(selected);
                                }}
                            />
                            {file ? (
                                <div className="sup-flex-align-center sup-gap-2 sup-text-primary">
                                    <LuFile size={20} />
                                    <span>{file.name}</span>
                                </div>
                            ) : (
                                <div className="sup-flex-column-align-center sup-text-muted">
                                    <LuRefreshCw size={24} className="sup-mb-2" />
                                    <span>Click to browse for replacement</span>
                                </div>
                            )}
                        </div>
                    </div>

                    <div className="sup-dialog__actions">
                        <button type="button" className="sup-btn sup-btn--secondary" onClick={onClose} disabled={isReplacing}>
                            <LuX size={16} /> Cancel
                        </button>
                        <button type="submit" className="sup-btn sup-btn--primary" disabled={!file || isReplacing}>
                            <LuUpload size={16} /> {isReplacing ? "Replacing..." : "Replace File"}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default DocumentReplaceDialog;