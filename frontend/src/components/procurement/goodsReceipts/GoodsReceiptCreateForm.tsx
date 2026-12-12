import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { GoodsReceiptInput, GoodsReceiptLineInput } from "@/types/procurement";
import { useGoodsReceipts, usePurchaseOrderDetail } from "@/hooks/procurement";
import GoodsReceiptLineEditor from "./GoodsReceiptLineEditor";

interface GoodsReceiptCreateFormProps {
    tenantSlug: string;
    orderId: string;
    defaultWarehouseId?: string | null;
    onCreated?: (id: string) => void;
    onCancel?: () => void;
}

export const GoodsReceiptCreateForm = ({ tenantSlug, orderId, defaultWarehouseId, onCreated, onCancel }: GoodsReceiptCreateFormProps) => {
    const navigate = useNavigate();
    const { create, mutationLoading, mutationError } = useGoodsReceipts();
    const { item: order, fetchDetail: fetchOrder } = usePurchaseOrderDetail();
    const [warehouse, setWarehouse] = useState(defaultWarehouseId ?? "");
    const [supplierReference, setSupplierReference] = useState("");
    const [trackingNumber, setTrackingNumber] = useState("");
    const [externalReference, setExternalReference] = useState("");
    const [notes, setNotes] = useState("");
    const [lines, setLines] = useState<GoodsReceiptLineInput[]>([]);
    const [localError, setLocalError] = useState<string | null>(null);

    useEffect(() => {
        if (!tenantSlug || !orderId) {
            return;
        }
        fetchOrder(tenantSlug, orderId).catch(() => undefined);
    }, [tenantSlug, orderId, fetchOrder]);

    useEffect(() => {
        if (order && !warehouse) {
            setWarehouse(order.destination_warehouse ?? "");
        }
    }, [order, warehouse]);

    const orderLines = useMemo(() => order?.lines ?? [], [order]);
    const canSubmit = useMemo(() => lines.length > 0 && lines.every((line) => Number(line.quantity) > 0), [lines]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        setLocalError(null);
        if (!canSubmit) {
            setLocalError("At least one line with a positive quantity is required.");
            return;
        }
        const payload: GoodsReceiptInput = {
            purchase_order: orderId,
            warehouse: warehouse || undefined,
            supplier_reference: supplierReference,
            tracking_number: trackingNumber,
            external_reference: externalReference,
            notes,
            lines,
        };
        try {
            const result = await create(tenantSlug, payload);
            if (onCreated) {
                onCreated(result.id);
            } else {
                navigate(`/t/${tenantSlug}/procurement/receipts/${result.id}`);
            }
        } catch {
            // surfaced via mutationError
        }
    };

    if (!order) {
        return <div className="proc-form__loading">Loading purchase order...</div>;
    }

    return (
        <form className="proc-form" onSubmit={handleSubmit}>
            <div className="proc-form__grid">
                <label className="proc-field">
                    <span className="proc-field__label">Warehouse</span>
                    <input type="text" className="proc-input" value={warehouse} onChange={(event) => setWarehouse(event.target.value)} />
                </label>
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
            <GoodsReceiptLineEditor lines={lines} orderLines={orderLines} onChange={setLines} disabled={mutationLoading} />
            {localError ? <p className="proc-form__error">{localError}</p> : null}
            {mutationError ? <p className="proc-form__error">{mutationError.message}</p> : null}
            <div className="proc-form__actions">
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="proc-btn proc-btn--primary" disabled={mutationLoading || !canSubmit}>
                    {mutationLoading ? "Creating..." : "Create receipt"}
                </button>
            </div>
        </form>
    );
};

export default GoodsReceiptCreateForm;