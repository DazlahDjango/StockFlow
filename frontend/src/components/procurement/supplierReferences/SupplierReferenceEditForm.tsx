import { useEffect, useState } from "react";
import type { SupplierOrderReferenceStatus, SupplierOrderReferenceUpdateInput } from "@/types/procurement";
import { useSupplierOrderReferenceDetail, useSupplierOrderReferences } from "@/hooks/procurement";
import { SUPPLIER_REFERENCE_STATUS_LABELS } from "@/constants/custom/procurement";

interface SupplierReferenceEditFormProps {
    tenantSlug: string;
    referenceId: string;
    onSaved?: () => void;
    onCancel?: () => void;
}

const STATUS_OPTIONS = Object.entries(SUPPLIER_REFERENCE_STATUS_LABELS) as Array<[SupplierOrderReferenceStatus, string]>;

export const SupplierReferenceEditForm = ({ tenantSlug, referenceId, onSaved, onCancel }: SupplierReferenceEditFormProps) => {
    const { item, loading, error, fetchDetail, mutationLoading } = useSupplierOrderReferenceDetail();
    const { update, mutationError } = useSupplierOrderReferences();
    const [reference, setReference] = useState("");
    const [status, setStatus] = useState<SupplierOrderReferenceStatus>("active");
    const [notes, setNotes] = useState("");
    const [initialized, setInitialized] = useState(false);

    useEffect(() => {
        if (!tenantSlug || !referenceId) {
            return;
        }
        fetchDetail(tenantSlug, referenceId).catch(() => undefined);
    }, [tenantSlug, referenceId, fetchDetail]);

    useEffect(() => {
        if (item && !initialized) {
            setReference(item.reference);
            setStatus(item.status);
            setNotes(item.notes);
            setInitialized(true);
        }
    }, [item, initialized]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        const payload: SupplierOrderReferenceUpdateInput = {
            reference: reference.trim(),
            status,
            notes,
        };
        try {
            await update(tenantSlug, referenceId, payload);
            onSaved?.();
        } catch {
            // surfaced via mutationError
        }
    };

    if (loading && !item) {
        return <div className="proc-form__loading">Loading reference...</div>;
    }
    if (error) {
        return <div className="proc-form__error">{error.message}</div>;
    }

    return (
        <form className="proc-form" onSubmit={handleSubmit}>
            <div className="proc-form__grid">
                <label className="proc-field">
                    <span className="proc-field__label">Reference</span>
                    <input type="text" className="proc-input" value={reference} onChange={(event) => setReference(event.target.value)} />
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
            {mutationError ? <p className="proc-form__error">{mutationError.message}</p> : null}
            <div className="proc-form__actions">
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="proc-btn proc-btn--primary" disabled={mutationLoading || !item}>
                    {mutationLoading ? "Saving..." : "Save changes"}
                </button>
            </div>
        </form>
    );
};

export default SupplierReferenceEditForm;