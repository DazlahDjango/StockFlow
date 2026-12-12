// frontend/src/components/suppliers/suppliers/SupplierStatusChangeDialog.tsx

import { useState } from "react";
import type { Supplier, SupplierStatus } from "@/types/suppliers";
import { SUPPLIER_STATUS_OPTIONS } from "@/utils/suppliers";

interface SupplierStatusChangeDialogProps {
    supplier: Supplier;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: (status: SupplierStatus, reason?: string) => void;
    isLoading?: boolean;
}

const SupplierStatusChangeDialog = ({ supplier, isOpen, onClose, onConfirm, isLoading }: SupplierStatusChangeDialogProps) => {
    const [status, setStatus] = useState<SupplierStatus>(supplier.status);
    const [reason, setReason] = useState("");

    if (!isOpen) return null;

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog">
                <h3 className="sup-dialog__title">Change Status</h3>
                <div className="sup-form__group">
                    <label>New Status</label>
                    <select className="sup-input" value={status} onChange={(e) => setStatus(e.target.value as SupplierStatus)}>
                        {SUPPLIER_STATUS_OPTIONS.map(opt => (
                            <option key={opt.value} value={opt.value}>{opt.label}</option>
                        ))}
                    </select>
                </div>
                <div className="sup-form__group">
                    <label>Reason</label>
                    <input type="text" className="sup-input" value={reason} onChange={(e) => setReason(e.target.value)} />
                </div>
                <div className="sup-dialog__actions">
                    <button className="sup-btn sup-btn--secondary" onClick={onClose}>Cancel</button>
                    <button className="sup-btn sup-btn--primary" onClick={() => onConfirm(status, reason)} disabled={isLoading}>
                        {isLoading ? "Updating..." : "Update Status"}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default SupplierStatusChangeDialog;