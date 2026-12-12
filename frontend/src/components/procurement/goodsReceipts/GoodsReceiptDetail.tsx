import { useEffect, useMemo } from "react";
import { useNavigate } from "react-router-dom";
import { Pencil, Send, X, Undo2, Trash2 } from "lucide-react";
import { useGoodsReceiptDetail, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import { LineItemsTable, ProcurementEmptyState, ReferenceCell } from "@/components/procurement/common";
import { goodsReceiptActions, receiptLineStatusLabel, statusTone } from "@/utils/procurement";
import GoodsReceiptStatusBadge from "./GoodsReceiptStatusBadge";
import GoodsReceiptReconciliationPanel from "./GoodsReceiptReconciliationPanel";

interface GoodsReceiptDetailProps {
    receiptId: string;
    onEdit?: () => void;
    onPost?: () => void;
    onCancel?: () => void;
    onReverse?: () => void;
    onDelete?: () => void;
}

export const GoodsReceiptDetail = ({ receiptId, onEdit, onPost, onCancel, onReverse, onDelete }: GoodsReceiptDetailProps) => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { item, loading, error, lineCount, totalQuantity, postedLineCount, fetchDetail, reset } = useGoodsReceiptDetail();

    useEffect(() => {
        if (!tenantSlug || !receiptId) {
            return;
        }
        fetchDetail(tenantSlug, receiptId).catch(() => undefined);
        return () => {
            reset();
        };
    }, [tenantSlug, receiptId, fetchDetail, reset]);

    const actions = useMemo(() => (item ? goodsReceiptActions(item.status) : null), [item]);

    if (!isReady) {
        return null;
    }
    if (loading && !item) {
        return <div className="proc-detail__loading">Loading goods receipt...</div>;
    }
    if (error) {
        return <div className="proc-detail__error">{error.message}</div>;
    }
    if (!item) {
        return (
            <ProcurementEmptyState
                title="Receipt not found"
                description="The goods receipt could not be loaded."
                action={<button type="button" className="proc-btn proc-btn--primary" onClick={() => navigate(`/t/${tenantSlug}/procurement/receipts`)}>Back to list</button>}
            />
        );
    }

    const lineColumns = [
        { key: "position", header: "#", width: "40px", align: "left" as const, render: (line: typeof item.lines[number]) => line.position },
        { key: "product", header: "Product", align: "left" as const, render: (line: typeof item.lines[number]) => line.product_name },
        { key: "sku", header: "SKU", align: "left" as const, render: (line: typeof item.lines[number]) => line.product_sku },
        { key: "uom", header: "UOM", align: "left" as const, render: (line: typeof item.lines[number]) => line.unit_of_measure },
        { key: "quantity", header: "Quantity", align: "right" as const, render: (line: typeof item.lines[number]) => line.quantity },
        {
            key: "status",
            header: "Status",
            align: "left" as const,
            render: (line: typeof item.lines[number]) => (
                <span className={`proc-badge proc-badge--${statusTone(line.status)}`.trim()}>{receiptLineStatusLabel(line.status)}</span>
            ),
        },
    ];

    return (
        <section className="proc-detail">
            <header className="proc-detail__header">
                <div className="proc-detail__title-wrap">
                    <ReferenceCell reference={item.reference} />
                    <GoodsReceiptStatusBadge status={item.status} />
                    <h2 className="proc-detail__title">{item.supplier}</h2>
                </div>
                <div className="proc-detail__actions">
                    {actions?.canEdit ? <button type="button" className="proc-btn proc-btn--ghost" onClick={onEdit}><Pencil size={14} /> Edit</button> : null}
                    {actions?.canPost ? <button type="button" className="proc-btn proc-btn--primary" onClick={onPost}><Send size={14} /> Post</button> : null}
                    {actions?.canReverse ? <button type="button" className="proc-btn proc-btn--warning" onClick={onReverse}><Undo2 size={14} /> Reverse</button> : null}
                    {actions?.canCancel ? <button type="button" className="proc-btn proc-btn--danger" onClick={onCancel}><X size={14} /> Cancel</button> : null}
                    {actions?.canDelete ? <button type="button" className="proc-btn proc-btn--danger" onClick={onDelete}><Trash2 size={14} /> Delete</button> : null}
                </div>
            </header>
            <dl className="proc-detail__meta">
                <div className="proc-detail__meta-item"><dt>Purchase order</dt><dd>{item.purchase_order}</dd></div>
                <div className="proc-detail__meta-item"><dt>Warehouse</dt><dd>{item.warehouse}</dd></div>
                <div className="proc-detail__meta-item"><dt>Supplier reference</dt><dd>{item.supplier_reference || "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Tracking number</dt><dd>{item.tracking_number || "—"}</dd></div>
                <div className="proc-detail__meta-item"><dt>Lines</dt><dd>{lineCount}</dd></div>
                <div className="proc-detail__meta-item"><dt>Total quantity</dt><dd>{totalQuantity}</dd></div>
                <div className="proc-detail__meta-item"><dt>Posted lines</dt><dd>{postedLineCount}</dd></div>
                <div className="proc-detail__meta-item"><dt>Posted at</dt><dd>{item.posted_at ? new Date(item.posted_at).toLocaleString() : "—"}</dd></div>
            </dl>
            {item.notes ? <p className="proc-detail__notes">{item.notes}</p> : null}
            <LineItemsTable lines={item.lines} columns={lineColumns} />
            <GoodsReceiptReconciliationPanel receipt={item} />
        </section>
    );
};

export default GoodsReceiptDetail;