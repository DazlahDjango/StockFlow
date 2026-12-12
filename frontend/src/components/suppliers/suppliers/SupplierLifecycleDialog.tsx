// frontend/src/components/suppliers/suppliers/SupplierLifecycleDialog.tsx

import { useState } from "react";
import type { Supplier } from "@/types/suppliers";

interface SupplierLifecycleDialogProps {
    supplier: Supplier;
    isOpen: boolean;
    onClose: () => void;
    onAction: (action: "activate" | "deactivate" | "block" | "unblock" | "archive" | "restore", reason?: string) => void;
    isLoading?: boolean;
}

const SupplierLifecycleDialog = ({ supplier, isOpen, onClose, onAction, isLoading }: SupplierLifecycleDialogProps) => {
    const [reason, setReason] = useState("");

    if (!isOpen) return null;

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog">
                <h3 className="sup-dialog__title">Manage Lifecycle</h3>
                <p className="sup-dialog__desc">Update status for {supplier.name}. Current status: {supplier.status}</p>

                <div className="sup-form__group sup-mt-4">
                    <label>Reason (optional)</label>
                    <input type="text" className="sup-input" value={reason} onChange={(e) => setReason(e.target.value)} placeholder="Why are you making this change?" />
                </div>

                <div className="sup-dialog__actions sup-dialog__actions--column">
                    <button className="sup-btn sup-btn--primary" onClick={() => onAction("activate", reason)} disabled={isLoading}>Activate</button>
                    <button className="sup-btn sup-btn--secondary" onClick={() => onAction("deactivate", reason)} disabled={isLoading}>Deactivate</button>
                    <button className="sup-btn sup-btn--warning" onClick={() => onAction("block", reason)} disabled={isLoading}>Block</button>
                    <button className="sup-btn sup-btn--danger" onClick={() => onAction("archive", reason)} disabled={isLoading}>Archive</button>
                </div>

                <div className="sup-dialog__footer">
                    <button className="sup-btn sup-btn--ghost" onClick={onClose}>Close</button>
                </div>
            </div>
        </div>
    );
};

export default SupplierLifecycleDialog;