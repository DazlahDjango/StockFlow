import { useEffect, useState } from "react";
import type { GoodsReceiptLineInput, GoodsReceiptUpdateInput } from "@/types/procurement";
import { useGoodsReceiptDetail, useGoodsReceipts, usePurchaseOrderDetail } from "@/hooks/procurement";
import GoodsReceiptLineEditor from "./GoodsReceiptLineEditor";

interface GoodsReceiptEditFormProps {
    tenantSlug: string;
    receiptId: string;
    onSaved?: () => void;
    onCancel?: () => void;
}

export const GoodsReceiptEditForm = ({ tenantSlug, receiptId, onSaved, onCancel }: GoodsReceiptEditFormProps) => {
    const { item, loading, error, fetchDetail, mutationLoading } = useGoodsReceiptDetail();
    const { update, mutationError } = useGoodsReceipts();
    const { item: order, fetchDetail: fetchOrder } = usePurchaseOrderDetail();
    const [supplierReference, setSupplierReference] = useState("");
    const [trackingNumber, setTrackingNumber] = useState("");
    const [externalReference, setExternalReference] = useState("");
    const [notes, setNotes] = useState("");
    const [lines, setLines] = useState<GoodsReceiptLineInput[]>([]);
    const [initialized, setInitialized] = useState(false);

    useEffect(() => {
        if (!tenantSlug || !receiptId) {
            return;
        }
        fetchDetail(tenantSlug, receiptId).catch(() => undefined);
    }, [tenantSlug, receiptId, fetchDetail]);

    useEffect(() => {
        if (item && tenantSlug && !order) {
            fetchOrder(tenantSlug, item.purchase_order).catch(() => undefined);
        }
    }, [item, tenantSlug, order, fetchOrder]);

    useEffect(() => {
        if (item && !initialized) {
            setSupplierReference(item.supplier_reference);
            setTrackingNumber(item.tracking_number);
            setExternalReference(item.external_reference);
            setNotes(item.notes);
            setLines(item.lines.map((line) => ({
                id: line.id,
                purchase_order_line: line.purchase_order_line,
                product: line.product,
                product_sku: line.product_sku,
                product_name: line.product_name,
                unit_of_measure: line.unit_of_measure,
                quantity: line.quantity,
                position: line.position,
                notes: line.notes,
            })));
            setInitialized(true);
        }
    }, [item, initialized]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        const payload: GoodsReceiptUpdateInput = {
            supplier_reference: supplierReference,
            tracking_number: trackingNumber,
            external_reference: externalReference,
            notes,
            lines,
        };
        try {
            await update(tenantSlug, receiptId, payload);
            onSaved?.();
        } catch {
            // surfaced via mutationError
        }
    };

    if (loading && !item) {
        return <div className="proc-form__loading">Loading receipt...</div>;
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
            <GoodsReceiptLineEditor lines={lines} orderLines={order?.lines ?? []} onChange={setLines} disabled={mutationLoading} />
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

export default GoodsReceiptEditForm;