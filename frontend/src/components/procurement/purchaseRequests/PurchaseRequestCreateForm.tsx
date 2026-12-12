import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { PurchaseRequestInput, PurchaseRequestLineInput } from "@/types/procurement";
import { usePurchaseRequests } from "@/hooks/procurement";
import PurchaseRequestLineEditor from "./PurchaseRequestLineEditor";

interface PurchaseRequestCreateFormProps {
    tenantSlug: string;
    defaultWarehouseId?: string | null;
    defaultSupplierId?: string | null;
    onCreated?: (id: string) => void;
    onCancel?: () => void;
}

export const PurchaseRequestCreateForm = ({ tenantSlug, defaultWarehouseId, defaultSupplierId, onCreated, onCancel }: PurchaseRequestCreateFormProps) => {
    const navigate = useNavigate();
    const { create, mutationLoading, mutationError } = usePurchaseRequests();
    const [title, setTitle] = useState("");
    const [warehouseId, setWarehouseId] = useState(defaultWarehouseId ?? "");
    const [supplierId, setSupplierId] = useState(defaultSupplierId ?? "");
    const [currency, setCurrency] = useState("KES");
    const [externalReference, setExternalReference] = useState("");
    const [notes, setNotes] = useState("");
    const [lines, setLines] = useState<PurchaseRequestLineInput[]>([]);
    const [localError, setLocalError] = useState<string | null>(null);

    const canSubmit = useMemo(() => title.trim().length > 0 && lines.length > 0, [title, lines.length]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        setLocalError(null);
        if (!canSubmit) {
            setLocalError("Title and at least one line are required.");
            return;
        }
        const payload: PurchaseRequestInput = {
            title: title.trim(),
            warehouse: warehouseId || null,
            preferred_supplier: supplierId || null,
            currency,
            notes,
            external_reference: externalReference,
            lines,
        };
        try {
            const result = await create(tenantSlug, payload);
            if (onCreated) {
                onCreated(result.id);
            } else {
                navigate(`/t/${tenantSlug}/procurement/requests/${result.id}`);
            }
        } catch {
            // errors surfaced via mutationError
        }
    };

    return (
        <form className="proc-form" onSubmit={handleSubmit}>
            <div className="proc-form__grid">
                <label className="proc-field">
                    <span className="proc-field__label">Title</span>
                    <input type="text" className="proc-input" value={title} onChange={(event) => setTitle(event.target.value)} required />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Warehouse</span>
                    <input type="text" className="proc-input" value={warehouseId} onChange={(event) => setWarehouseId(event.target.value)} placeholder="Warehouse ID" />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Preferred supplier</span>
                    <input type="text" className="proc-input" value={supplierId} onChange={(event) => setSupplierId(event.target.value)} placeholder="Supplier ID" />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Currency</span>
                    <input type="text" className="proc-input" value={currency} onChange={(event) => setCurrency(event.target.value.toUpperCase())} maxLength={8} />
                </label>
                <label className="proc-field proc-field--wide">
                    <span className="proc-field__label">External reference</span>
                    <input type="text" className="proc-input" value={externalReference} onChange={(event) => setExternalReference(event.target.value)} />
                </label>
                <label className="proc-field proc-field--wide">
                    <span className="proc-field__label">Notes</span>
                    <textarea className="proc-textarea" rows={3} value={notes} onChange={(event) => setNotes(event.target.value)} />
                </label>
            </div>
            <PurchaseRequestLineEditor lines={lines} onChange={setLines} disabled={mutationLoading} />
            {localError ? <p className="proc-form__error">{localError}</p> : null}
            {mutationError ? <p className="proc-form__error">{mutationError.message}</p> : null}
            <div className="proc-form__actions">
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onCancel} disabled={mutationLoading}>
                    Cancel
                </button>
                <button type="submit" className="proc-btn proc-btn--primary" disabled={mutationLoading || !canSubmit}>
                    {mutationLoading ? "Creating..." : "Create request"}
                </button>
            </div>
        </form>
    );
};

export default PurchaseRequestCreateForm;