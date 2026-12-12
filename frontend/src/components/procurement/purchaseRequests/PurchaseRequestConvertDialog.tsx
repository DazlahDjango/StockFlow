import { useState } from "react";
import type { PurchaseRequest } from "@/types/procurement";
import { ProcurementConfirmDialog } from "@/components/procurement/common";

interface PurchaseRequestConvertDialogProps {
    open: boolean;
    request: PurchaseRequest | null;
    loading?: boolean;
    error?: string | null;
    onConfirm: (payload: { supplier: string; destination_warehouse?: string | null; priority?: string }) => void;
    onCancel: () => void;
}

export const PurchaseRequestConvertDialog = ({ open, request, loading, error, onConfirm, onCancel }: PurchaseRequestConvertDialogProps) => {
    const [supplier, setSupplier] = useState("");
    const [warehouse, setWarehouse] = useState("");
    const [priority, setPriority] = useState("normal");
    const [localError, setLocalError] = useState<string | null>(null);

    const handleConfirm = () => {
        if (!supplier.trim()) {
            setLocalError("A supplier is required to create the order.");
            return;
        }
        setLocalError(null);
        onConfirm({ supplier: supplier.trim(), destination_warehouse: warehouse || null, priority });
    };

    return (
        <ProcurementConfirmDialog
            open={open}
            title="Convert request to purchase order"
            description={
                <div className="proc-dialog__reason">
                    <label className="proc-field">
                        <span className="proc-field__label">Supplier</span>
                        <input type="text" className="proc-input" value={supplier} onChange={(event) => setSupplier(event.target.value)} placeholder={request?.preferred_supplier ?? "Supplier ID"} />
                    </label>
                    <label className="proc-field">
                        <span className="proc-field__label">Destination warehouse</span>
                        <input type="text" className="proc-input" value={warehouse} onChange={(event) => setWarehouse(event.target.value)} placeholder={request?.warehouse ?? "Warehouse ID"} />
                    </label>
                    <label className="proc-field">
                        <span className="proc-field__label">Priority</span>
                        <select className="proc-select" value={priority} onChange={(event) => setPriority(event.target.value)}>
                            <option value="low">Low</option>
                            <option value="normal">Normal</option>
                            <option value="high">High</option>
                            <option value="urgent">Urgent</option>
                        </select>
                    </label>
                    {localError ? <p className="proc-dialog__error">{localError}</p> : null}
                    {error ? <p className="proc-dialog__error">{error}</p> : null}
                </div>
            }
            confirmLabel="Create order"
            cancelLabel="Cancel"
            tone="primary"
            loading={loading}
            onConfirm={handleConfirm}
            onCancel={onCancel}
        />
    );
};

export default PurchaseRequestConvertDialog;