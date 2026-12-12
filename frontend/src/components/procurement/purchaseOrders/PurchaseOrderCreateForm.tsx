import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { ProcurementPriority, PurchaseOrderInput, PurchaseOrderLineInput } from "@/types/procurement";
import { usePurchaseOrders } from "@/hooks/procurement";
import { PROCUREMENT_PRIORITY_LABELS } from "@/constants/custom/procurement";
import PurchaseOrderLineEditor from "./PurchaseOrderLineEditor";

interface PurchaseOrderCreateFormProps {
    tenantSlug: string;
    defaultSupplierId?: string | null;
    defaultWarehouseId?: string | null;
    sourceRequestId?: string | null;
    onCreated?: (id: string) => void;
    onCancel?: () => void;
}

const PRIORITY_OPTIONS = Object.entries(PROCUREMENT_PRIORITY_LABELS) as Array<[ProcurementPriority, string]>;

export const PurchaseOrderCreateForm = ({ tenantSlug, defaultSupplierId, defaultWarehouseId, sourceRequestId, onCreated, onCancel }: PurchaseOrderCreateFormProps) => {
    const navigate = useNavigate();
    const { create, mutationLoading, mutationError } = usePurchaseOrders();
    const [supplier, setSupplier] = useState(defaultSupplierId ?? "");
    const [supplierReference, setSupplierReference] = useState("");
    const [warehouse, setWarehouse] = useState(defaultWarehouseId ?? "");
    const [priority, setPriority] = useState<ProcurementPriority>("normal");
    const [currency, setCurrency] = useState("KES");
    const [expectedDeliveryDate, setExpectedDeliveryDate] = useState("");
    const [trackingNumber, setTrackingNumber] = useState("");
    const [externalReference, setExternalReference] = useState("");
    const [notes, setNotes] = useState("");
    const [lines, setLines] = useState<PurchaseOrderLineInput[]>([]);
    const [localError, setLocalError] = useState<string | null>(null);

    const canSubmit = useMemo(() => supplier.trim().length > 0 && lines.length > 0, [supplier, lines.length]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        setLocalError(null);
        if (!canSubmit) {
            setLocalError("Supplier and at least one line are required.");
            return;
        }
        const payload: PurchaseOrderInput = {
            supplier: supplier.trim(),
            supplier_reference: supplierReference,
            destination_warehouse: warehouse || null,
            source_request: sourceRequestId ?? null,
            priority,
            currency,
            expected_delivery_date: expectedDeliveryDate || null,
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
                navigate(`/t/${tenantSlug}/procurement/orders/${result.id}`);
            }
        } catch {
            // surfaced via mutationError
        }
    };

    return (
        <form className="proc-form" onSubmit={handleSubmit}>
            <div className="proc-form__grid">
                <label className="proc-field">
                    <span className="proc-field__label">Supplier</span>
                    <input type="text" className="proc-input" value={supplier} onChange={(event) => setSupplier(event.target.value)} required />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Supplier reference</span>
                    <input type="text" className="proc-input" value={supplierReference} onChange={(event) => setSupplierReference(event.target.value)} />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Destination warehouse</span>
                    <input type="text" className="proc-input" value={warehouse} onChange={(event) => setWarehouse(event.target.value)} />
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
            {localError ? <p className="proc-form__error">{localError}</p> : null}
            {mutationError ? <p className="proc-form__error">{mutationError.message}</p> : null}
            <div className="proc-form__actions">
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="proc-btn proc-btn--primary" disabled={mutationLoading || !canSubmit}>
                    {mutationLoading ? "Creating..." : "Create order"}
                </button>
            </div>
        </form>
    );
};

export default PurchaseOrderCreateForm;