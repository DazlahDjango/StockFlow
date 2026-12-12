import { useEffect, useMemo } from "react";
import { useNavigate } from "react-router-dom";
import { Pencil, Send, CheckCircle2, XCircle, X, Lock, Trash2 } from "lucide-react";
import { usePurchaseOrderDetail, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import { CurrencyAmount, LineItemsTable, OutstandingQuantityBadge, ProcurementEmptyState, ReferenceCell } from "@/components/procurement/common";
import { purchaseOrderActions } from "@/utils/procurement";
import PurchaseOrderStatusBadge from "./PurchaseOrderStatusBadge";
import PurchaseOrderSupplierReferencesPanel from "./PurchaseOrderSupplierReferencesPanel";

interface PurchaseOrderDetailProps {
    orderId: string;
    onEdit?: () => void;
    onSubmit?: () => void;
    onApprove?: () => void;
    onReject?: () => void;
    onCancel?: () => void;
    onClose?: () => void;
    onDelete?: () => void;
}

export const PurchaseOrderDetail = ({ orderId, onEdit, onSubmit, onApprove, onReject, onCancel, onClose, onDelete }: PurchaseOrderDetailProps) => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { item, loading, error, lineCount, orderTotal, receivedTotal, outstandingTotal, fetchDetail, reset } = usePurchaseOrderDetail();

    useEffect(() => {
        if (!tenantSlug || !orderId) {
            return;
        }
        fetchDetail(tenantSlug, orderId).catch(() => undefined);
        return () => {
            reset();
        };
    }, [tenantSlug, orderId, fetchDetail, reset]);

    const actions = useMemo(() => (item ? purchaseOrderActions(item.status) : null), [item]);

    if (!isReady) {
        return null;
    }
    if (loading && !item) {
        return <div className="proc-detail__loading">Loading purchase order...</div>;
    }
    if (error) {
        return <div className="proc-detail__error">{error.message}</div>;
    }
    if (!item) {
        return (
            <ProcurementEmptyState
                title="Order not found"
                description="The purchase order could not be loaded."
                action={<button type="button" className="proc-btn proc-btn--primary" onClick={() => navigate(`/t/${tenantSlug}/procurement/orders`)}>Back to list</button>}
            />
        );
    }

    const lineColumns = [
        { key: "position", header: "#", width: "40px", align: "left" as const, render: (line: typeof item.lines[number]) => line.position },
        { key: "product", header: "Product", align: "left" as const, render: (line: typeof item.lines[number]) => line.product_name },
        { key: "sku", header: "SKU", align: "left" as const, render: (line: typeof item.lines[number]) => line.product_sku },
        { key: "uom", header: "UOM", align: "left" as const, render: (line: typeof item.lines[number]) => line.unit_of_measure },
        { key: "qty", header: "Qty", align: "right" as const, render: (line: typeof item.lines[number]) => line.quantity },
        { key: "received", header: "Received", align: "right" as const, render: (line: typeof item.lines[number]) => line.received_quantity },
        { key: "outstanding", header: "Outstanding", align: "right" as const, render: (line: typeof item.lines[number]) => <OutstandingQuantityBadge quantity={line.outstanding_quantity} /> },
        { key: "price", header: "Unit price", align: "right" as const, render: (line: typeof item.lines[number]) => <CurrencyAmount amount={line.unit_price} currency={item.currency} /> },
        { key: "total", header: "Line total", align: "right" as const, render: (line: typeof item.lines[number]) => <CurrencyAmount amount={line.line_total} currency={item.currency} /> },
    ];

    return (
        <section className="proc-detail">
            <header className="proc-detail__header">
                <div className="proc-detail__title-wrap">
                    <ReferenceCell reference={item.reference} />
                    <PurchaseOrderStatusBadge status={item.status} />
                    <h2 className="proc-detail__title">{item.supplier}</h2>
                </div>
                <div className="proc-detail__actions">
                    {actions?.canEdit ? <button type="button" className="proc-btn proc-btn--ghost" onClick={onEdit}><Pencil size={14} /> Edit</button> : null}
                    {actions?.canSubmit ? <button type="button" className="proc-btn proc-btn--primary" onClick={onSubmit}><Send size={14} /> Submit</button> : null}
                    {actions?.canApprove ? <button type="button" className="proc-btn proc-btn--success" onClick={onApprove}><CheckCircle2 size={14} /> Approve</button> : null}
                    {actions?.canReject ? <button type="button" className="proc-btn proc-btn--danger" onClick={onReject}><XCircle size={14} /> Reject</button> : null}
                    {actions?.canClose ? <button type="button" className="proc-btn proc-btn--warning" onClick={onClose}><Lock size={14} /> Close</button> : null}
                    {actions?.canCancel ? <button type="button" className="proc-btn proc-btn--danger" onClick={onCancel}><X size={14} /> Cancel</button> : null}
                    {actions?.canDelete ? <button type="button" className="proc-btn proc-btn--danger" onClick={onDelete}><Trash2 size={14} /> Delete</button> : null}
                </div>
            </header>
            <dl className="proc-detail__meta">
                <div className="proc-detail__meta-item"><dt>Supplier reference</dt><dd>{item.supplier_reference || "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Destination warehouse</dt><dd>{item.destination_warehouse ?? "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Priority</dt><dd>{item.priority}</dd></div>
                <div className="proc-detail__meta-item"><dt>Currency</dt><dd>{item.currency || "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Expected delivery</dt><dd>{item.expected_delivery_date ?? "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Tracking number</dt><dd>{item.tracking_number || "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Lines</dt><dd>{lineCount}</dd></div>
                <div className="proc-detail__meta-item"><dt>Received</dt><dd>{receivedTotal}</dd></div>
                <div className="proc-detail__meta-item"><dt>Outstanding</dt><dd>{outstandingTotal}</dd></div>
                <div className="proc-detail__meta-item"><dt>Order total</dt><dd><CurrencyAmount amount={orderTotal} currency={item.currency} /></dd></div>
            </dl>
            {item.notes ? <p className="proc-detail__notes">{item.notes}</p> : null}
            <LineItemsTable lines={item.lines} columns={lineColumns} totalLabel="Order total" totalValue={<CurrencyAmount amount={orderTotal} currency={item.currency} />} />
            <PurchaseOrderSupplierReferencesPanel orderId={orderId} />
        </section>
    );
};

export default PurchaseOrderDetail;