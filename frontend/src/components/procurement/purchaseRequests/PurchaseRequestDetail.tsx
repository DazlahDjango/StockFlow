import { useEffect, useMemo } from "react";
import { useNavigate } from "react-router-dom";
import { Pencil, Send, X, ArrowRightLeft, Trash2 } from "lucide-react";
import { usePurchaseRequestDetail, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import { CurrencyAmount, LineItemsTable, ReferenceCell, ProcurementEmptyState } from "@/components/procurement/common";
import { purchaseRequestActions } from "@/utils/procurement";
import PurchaseRequestStatusBadge from "./PurchaseRequestStatusBadge";

interface PurchaseRequestDetailProps {
    requestId: string;
    onEdit?: () => void;
    onSubmit?: () => void;
    onCancel?: () => void;
    onConvert?: () => void;
    onDelete?: () => void;
}

export const PurchaseRequestDetail = ({ requestId, onEdit, onSubmit, onCancel, onConvert, onDelete }: PurchaseRequestDetailProps) => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { item, loading, error, lineCount, totalQuantity, estimatedTotal, fetchDetail, reset } = usePurchaseRequestDetail();

    useEffect(() => {
        if (!tenantSlug || !requestId) {
            return;
        }
        fetchDetail(tenantSlug, requestId).catch(() => undefined);
        return () => {
            reset();
        };
    }, [tenantSlug, requestId, fetchDetail, reset]);

    const actions = useMemo(() => (item ? purchaseRequestActions(item.status) : null), [item]);

    if (!isReady) {
        return null;
    }
    if (loading && !item) {
        return <div className="proc-detail__loading">Loading purchase request...</div>;
    }
    if (error) {
        return <div className="proc-detail__error">{error.message}</div>;
    }
    if (!item) {
        return (
            <ProcurementEmptyState
                title="Request not found"
                description="The purchase request could not be loaded."
                action={<button type="button" className="proc-btn proc-btn--primary" onClick={() => navigate(`/t/${tenantSlug}/procurement/requests`)}>Back to list</button>}
            />
        );
    }

    const lineColumns = [
        { key: "position", header: "#", width: "40px", align: "left" as const, render: (line: typeof item.lines[number]) => line.position },
        { key: "product", header: "Product", align: "left" as const, render: (line: typeof item.lines[number]) => line.product_name },
        { key: "sku", header: "SKU", align: "left" as const, render: (line: typeof item.lines[number]) => line.product_sku },
        { key: "uom", header: "UOM", align: "left" as const, render: (line: typeof item.lines[number]) => line.unit_of_measure },
        { key: "quantity", header: "Qty", align: "right" as const, render: (line: typeof item.lines[number]) => line.quantity },
        { key: "price", header: "Unit price", align: "right" as const, render: (line: typeof item.lines[number]) => <CurrencyAmount amount={line.estimated_unit_price} currency={item.currency} /> },
        { key: "total", header: "Line total", align: "right" as const, render: (line: typeof item.lines[number]) => <CurrencyAmount amount={line.line_total} currency={item.currency} /> },
    ];

    return (
        <section className="proc-detail">
            <header className="proc-detail__header">
                <div className="proc-detail__title-wrap">
                    <ReferenceCell reference={item.reference} />
                    <PurchaseRequestStatusBadge status={item.status} />
                    <h2 className="proc-detail__title">{item.title}</h2>
                </div>
                <div className="proc-detail__actions">
                    {actions?.canEdit ? <button type="button" className="proc-btn proc-btn--ghost" onClick={onEdit}><Pencil size={14} /> Edit</button> : null}
                    {actions?.canSubmit ? <button type="button" className="proc-btn proc-btn--primary" onClick={onSubmit}><Send size={14} /> Submit</button> : null}
                    {actions?.canConvert ? <button type="button" className="proc-btn proc-btn--primary" onClick={onConvert}><ArrowRightLeft size={14} /> Convert</button> : null}
                    {actions?.canCancel ? <button type="button" className="proc-btn proc-btn--danger" onClick={onCancel}><X size={14} /> Cancel</button> : null}
                    {actions?.canDelete ? <button type="button" className="proc-btn proc-btn--danger" onClick={onDelete}><Trash2 size={14} /> Delete</button> : null}
                </div>
            </header>
            <dl className="proc-detail__meta">
                <div className="proc-detail__meta-item"><dt>Warehouse</dt><dd>{item.warehouse ?? "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Preferred supplier</dt><dd>{item.preferred_supplier ?? "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Currency</dt><dd>{item.currency || "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>External reference</dt><dd>{item.external_reference || "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Lines</dt><dd>{lineCount}</dd></div>
                <div className="proc-detail__meta-item"><dt>Total quantity</dt><dd>{totalQuantity}</dd></div>
                <div className="proc-detail__meta-item"><dt>Estimated total</dt><dd><CurrencyAmount amount={estimatedTotal} currency={item.currency} /></dd></div>
            </dl>
            {item.notes ? <p className="proc-detail__notes">{item.notes}</p> : null}
            <LineItemsTable lines={item.lines} columns={lineColumns} totalLabel="Estimated total" totalValue={<CurrencyAmount amount={estimatedTotal} currency={item.currency} />} />
        </section>
    );
};

export default PurchaseRequestDetail;