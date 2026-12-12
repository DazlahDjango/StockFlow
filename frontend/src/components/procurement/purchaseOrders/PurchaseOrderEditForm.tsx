import { useEffect, useState } from "react";
import type { ProcurementPriority, PurchaseOrderLineInput, PurchaseOrderUpdateInput } from "@/types/procurement";
import { usePurchaseOrderDetail, usePurchaseOrders } from "@/hooks/procurement";
import { PROCUREMENT_PRIORITY_LABELS } from "@/constants/custom/procurement";
import PurchaseOrderLineEditor from "./PurchaseOrderLineEditor";

interface PurchaseOrderEditFormProps {
    tenantSlug: string;
    orderId: string;
    onSaved?: () => void;
    onCancel?: () => void;
}

const PRIORITY_OPTIONS = Object.entries(PROCUREMENT_PRIORITY_LABELS) as Array<[ProcurementPriority, string]>;

export const PurchaseOrderEditForm = ({ tenantSlug, orderId, onSaved, onCancel }: PurchaseOrderEditFormProps) => {
    const { item, loading, error, fetchDetail, mutationLoading } = usePurchaseOrderDetail();
    const { update, mutationError } = usePurchaseOrders();
    const [supplierReference, setSupplierReference] = useState("");
    const [priority, setPriority] = useState<ProcurementPriority>("normal");
    const [currency, setCurrency] = useState("KES");
    const [expectedDeliveryDate, setExpectedDeliveryDate] = useState("");
    const [trackingNumber, setTrackingNumber] = useState("");
    const [externalReference, setExternalReference] = useState("");
    const [notes, setNotes] = useState("");
    const [lines, setLines] = useState<PurchaseOrderLineInput[]>([]);
    const [initialized, setInitialized] = useState(false);

    useEffect(() => {
        if (!tenantSlug || !orderId) {
            return;
        }
        fetchDetail(tenantSlug, orderId).catch(() => undefined);
    }, [tenantSlug, orderId, fetchDetail]);

    useEffect(() => {
        if (item && !initialized) {
            setSupplierReference(item.supplier_reference);
            setPriority(item.priority);
            setCurrency(item.currency || "KES");
            setExpectedDeliveryDate(item.expected_delivery_date ?? "");
            setTrackingNumber(item.tracking_number);
            setExternalReference(item.external_reference);
            setNotes(item.notes);
            setLines(item.lines.map((line) => ({
                id: line.id,
                product: line.product,
                product_sku: line.product_sku,
                product_name: line.product_name,
                unit_of_measure: line.unit_of_measure,
                quantity: line.quantity,
                unit_price: line.unit_price,
                discount_percent: line.discount_percent,
                tax_percent: line.tax_percent,
                position: line.position,
                notes: line.notes,
            })));
            setInitialized(true);
        }
    }, [item, initialized]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        const payload: PurchaseOrderUpdateInput = {
            supplier_reference: supplierReference,
            priority,
            currency,
            expected_delivery_date: expectedDeliveryDate || null,
            tracking_number: trackingNumber,
            external_reference: externalReference,
            notes,
            lines,
        };
        try {
            await update(tenantSlug, orderId, payload);
            onSaved?.();
        } catch {
            // surfaced via mutationError
        }
    };

    if (loading && !item) {
        return <div className="proc-form__loading">Loading order...</div>;
    }
    if (error) {
        return <div className="proc-form__error">{error.message}</div>;
    }

    return (
        <form className="proc-form" onSubmit={handleSubmit}>
            <div className="proc-form__grid">
                <label className="proc-field">
                    <span className="proc-field__label">Supplier reference</span>
                    <input type="text" className="proc-input" value={supplierReference} onChange={(event) => setSupplierReference(event.target.value)} />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Priority</span>
                    <select className="proc-select" value={priority} onChange={(event) => setPriority(event.target.value as ProcurementPriority)}>
                        {PRIORITY_OPTIONS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                    </select>
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Currency</span>
                    <input type="text" className="proc-input" value={currency} onChange={(event) => setCurrency(event.target.value.toUpperCase())} maxLength={8} />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Expected delivery</span>
                    <input type="date" className="proc-input" value={expectedDeliveryDate} onChange={(event) => setExpectedDeliveryDate(event.target.value)} />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Tracking number</span>
                    <input type="text" className="proc-input" value={trackingNumber} onChange={(event) => setTrackingNumber(event.target.value)} />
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
            <PurchaseOrderLineEditor lines={lines} onChange={setLines} disabled={mutationLoading} />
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

export default PurchaseOrderEditForm;