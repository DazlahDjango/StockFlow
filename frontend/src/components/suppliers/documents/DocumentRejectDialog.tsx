// frontend/src/components/suppliers/documents/DocumentRejectDialog.tsx

import { useState } from "react";
import type { SupplierDocument } from "@/types/suppliers";
import { LuX, LuBan } from "react-icons/lu";

interface DocumentRejectDialogProps {
    document: SupplierDocument | null;
    isOpen: boolean;
    onClose: () => void;
    onReject: (reason: string) => void;
    isRejecting?: boolean;
}

const DocumentRejectDialog = ({ document, isOpen, onClose, onReject, isRejecting }: DocumentRejectDialogProps) => {
    const [reason, setReason] = useState("");

    if (!isOpen || !document) return null;

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog">
                <h3 className="sup-dialog__title">Reject Document</h3>
                <p className="sup-dialog__desc">Please provide a reason for rejecting "{document.title}".</p>

                <div className="sup-form">
                    <div className="sup-form__group">
                        <label>Rejection Reason *</label>
                        <textarea
                            className="sup-input sup-input--textarea"
                            rows={3}
                            value={reason}
                            onChange={(e) => setReason(e.target.value)}
                            placeholder="e.g. Blurry scan, wrong document type, expired..."
                        />
                    </div>

                    <div className="sup-dialog__actions">
                        <button type="button" className="sup-btn sup-btn--secondary" onClick={onClose} disabled={isRejecting}>
                            <LuX size={16} /> Cancel
                        </button>
                        <button type="button" className="sup-btn sup-btn--danger" onClick={() => onReject(reason)} disabled={!reason.trim() || isRejecting}>
                            <LuBan size={16} /> {isRejecting ? "Rejecting..." : "Reject Document"}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default DocumentRejectDialog;