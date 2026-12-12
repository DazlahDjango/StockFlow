import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { SupplierOrderReferenceInput, SupplierOrderReferenceStatus } from "@/types/procurement";
import { useSupplierOrderReferences } from "@/hooks/procurement";
import { SUPPLIER_REFERENCE_STATUS_LABELS } from "@/constants/custom/procurement";

interface SupplierReferenceCreateFormProps {
    tenantSlug: string;
    defaultOrderId?: string | null;
    defaultSupplierId?: string | null;
    onCreated?: (id: string) => void;
    onCancel?: () => void;
}

const STATUS_OPTIONS = Object.entries(SUPPLIER_REFERENCE_STATUS_LABELS) as Array<[SupplierOrderReferenceStatus, string]>;

export const SupplierReferenceCreateForm = ({ tenantSlug, defaultOrderId, defaultSupplierId, onCreated, onCancel }: SupplierReferenceCreateFormProps) => {
    const navigate = useNavigate();
    const { create, mutationLoading, mutationError } = useSupplierOrderReferences();
    const [orderId, setOrderId] = useState(defaultOrderId ?? "");
    const [supplierId, setSupplierId] = useState(defaultSupplierId ?? "");
    const [reference, setReference] = useState("");
    const [status, setStatus] = useState<SupplierOrderReferenceStatus>("active");
    const [notes, setNotes] = useState("");
    const [localError, setLocalError] = useState<string | null>(null);

    const canSubmit = useMemo(() => orderId.trim().length > 0 && supplierId.trim().length > 0 && reference.trim().length > 0, [orderId, supplierId, reference]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        setLocalError(null);
        if (!canSubmit) {
            setLocalError("Purchase order, supplier and reference are required.");
            return;
        }
        const payload: SupplierOrderReferenceInput = {
            purchase_order: orderId.trim(),
            supplier: supplierId.trim(),
            reference: reference.trim(),
            status,
            notes,
        };
        try {
            const result = await create(tenantSlug, payload);
            if (onCreated) {
                onCreated(result.id);
            } else {
                navigate(`/t/${tenantSlug}/procurement/supplier-references/${result.id}`);
            }
        } catch {
            // surfaced via mutationError
        }
    };

    return (
        <form className="proc-form" onSubmit={handleSubmit}>
            <div className="proc-form__grid">
                <label className="proc-field">
                    <span className="proc-field__label">Purchase order</span>
                    <input type="text" className="proc-input" value={orderId} onChange={(event) => setOrderId(event.target.value)} required />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Supplier</span>
                    <input type="text" className="proc-input" value={supplierId} onChange={(event) => setSupplierId(event.target.value)} required />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Reference</span>
                    <input type="text" className="proc-input" value={reference} onChange={(event) => setReference(event.target.value)} required />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Status</span>
                    <select className="proc-select" value={status} onChange={(event) => setStatus(event.target.value as SupplierOrderReferenceStatus)}>
                        {STATUS_OPTIONS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                    </select>
                </label>
                <label className="proc-field proc-field--wide">
                    <span className="proc-field__label">Notes</span>
                    <textarea className="proc-textarea" rows={3} value={notes} onChange={(event) => setNotes(event.target.value)} />
                </label>
            </div>
            {localError ? <p className="proc-form__error">{localError}</p> : null}
            {mutationError ? <p className="proc-form__error">{mutationError.message}</p> : null}
            <div className="proc-form__actions">
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="proc-btn proc-btn--primary" disabled={mutationLoading || !canSubmit}>
                    {mutationLoading ? "Creating..." : "Create reference"}
                </button>
            </div>
        </form>
    );
};

export default SupplierReferenceCreateForm;