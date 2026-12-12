// frontend/src/components/suppliers/suppliers/SupplierBulkUpdateDialog.tsx

import { useState } from "react";
import type { SupplierBulkUpdateEntry, SupplierRiskLevel } from "@/types/suppliers";
import { SUPPLIER_RISK_OPTIONS } from "@/utils/suppliers";

interface SupplierBulkUpdateDialogProps {
    isOpen: boolean;
    selectedIds: number[];
    onClose: () => void;
    onConfirm: (updates: SupplierBulkUpdateEntry[]) => void;
    isLoading?: boolean;
}

const SupplierBulkUpdateDialog = ({ isOpen, selectedIds, onClose, onConfirm, isLoading }: SupplierBulkUpdateDialogProps) => {
    const [riskLevel, setRiskLevel] = useState<SupplierRiskLevel | "">("");

    if (!isOpen) return null;

    const handleConfirm = () => {
        const updates = selectedIds.map(id => ({
            id,
            ...(riskLevel && { risk_level: riskLevel })
        }));
        onConfirm(updates);
    };

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog">
                <h3 className="sup-dialog__title">Bulk Update Suppliers</h3>
                <p className="sup-dialog__desc">Updating {selectedIds.length} suppliers at once.</p>

                <div className="sup-form__group">
                    <label>Set Risk Level To</label>
                    <select className="sup-input" value={riskLevel} onChange={(e) => setRiskLevel(e.target.value as SupplierRiskLevel)}>
                        <option value="">-- No change --</option>
                        {SUPPLIER_RISK_OPTIONS.map(opt => (
                            <option key={opt.value} value={opt.value}>{opt.label}</option>
                        ))}
                    </select>
                </div>

                <div className="sup-dialog__actions">
                    <button className="sup-btn sup-btn--secondary" onClick={onClose}>Cancel</button>
                    <button className="sup-btn sup-btn--primary" onClick={handleConfirm} disabled={isLoading || !riskLevel}>
                        {isLoading ? "Updating..." : "Apply Changes"}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default SupplierBulkUpdateDialog;