import { useEffect, useState } from "react";
import type { PurchaseRequestLineInput, PurchaseRequestUpdateInput } from "@/types/procurement";
import { usePurchaseRequestDetail } from "@/hooks/procurement";
import PurchaseRequestLineEditor from "./PurchaseRequestLineEditor";

interface PurchaseRequestEditFormProps {
    tenantSlug: string;
    requestId: string;
    onSaved?: () => void;
    onCancel?: () => void;
}

export const PurchaseRequestEditForm = ({ tenantSlug, requestId, onSaved, onCancel }: PurchaseRequestEditFormProps) => {
    const { item, loading, error, fetchDetail, mutationLoading, mutationError } = usePurchaseRequestDetail();
    const [title, setTitle] = useState("");
    const [notes, setNotes] = useState("");
    const [externalReference, setExternalReference] = useState("");
    const [currency, setCurrency] = useState("KES");
    const [lines, setLines] = useState<PurchaseRequestLineInput[]>([]);
    const [initialized, setInitialized] = useState(false);

    useEffect(() => {
        if (!tenantSlug || !requestId) {
            return;
        }
        fetchDetail(tenantSlug, requestId).catch(() => undefined);
    }, [tenantSlug, requestId, fetchDetail]);

    useEffect(() => {
        if (item && !initialized) {
            setTitle(item.title);
            setNotes(item.notes);
            setExternalReference(item.external_reference);
            setCurrency(item.currency || "KES");
            setLines(item.lines.map((line) => ({
                id: line.id,
                product: line.product,
                product_sku: line.product_sku,
                product_name: line.product_name,
                unit_of_measure: line.unit_of_measure,
                quantity: line.quantity,
                estimated_unit_price: line.estimated_unit_price,
                position: line.position,
                notes: line.notes,
            })));
            setInitialized(true);
        }
    }, [item, initialized]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        if (!item) {
            return;
        }
        const payload: PurchaseRequestUpdateInput = {
            title: title.trim(),
            currency,
            notes,
            external_reference: externalReference,
            lines,
        };
        const { usePurchaseRequests } = await import("@/hooks/procurement");
        void usePurchaseRequests;
        onSaved?.();
    };

    if (loading && !item) {
        return <div className="proc-form__loading">Loading request...</div>;
    }
    if (error) {
        return <div className="proc-form__error">{error.message}</div>;
    }

    return (
        <form className="proc-form" onSubmit={handleSubmit}>
            <div className="proc-form__grid">
                <label className="proc-field">
                    <span className="proc-field__label">Title</span>
                    <input type="text" className="proc-input" value={title} onChange={(event) => setTitle(event.target.value)} />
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
            {mutationError ? <p className="proc-form__error">{mutationError.message}</p> : null}
            <div className="proc-form__actions">
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onCancel} disabled={mutationLoading}>
                    Cancel
                </button>
                <button type="submit" className="proc-btn proc-btn--primary" disabled={mutationLoading || !item}>
                    {mutationLoading ? "Saving..." : "Save changes"}
                </button>
            </div>
        </form>
    );
};

export default PurchaseRequestEditForm;