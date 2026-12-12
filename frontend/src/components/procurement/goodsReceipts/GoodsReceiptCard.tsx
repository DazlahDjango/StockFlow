import type { GoodsReceiptListItem } from "@/types/procurement";
import { ReferenceCell } from "@/components/procurement/common";
import GoodsReceiptStatusBadge from "./GoodsReceiptStatusBadge";

interface GoodsReceiptCardProps {
    item: GoodsReceiptListItem;
    onSelect?: (id: string) => void;
}

export const GoodsReceiptCard = ({ item, onSelect }: GoodsReceiptCardProps) => {
    return (
        <article className="proc-card" onClick={() => onSelect?.(item.id)}>
            <header className="proc-card__header">
                <ReferenceCell reference={item.reference} />
                <GoodsReceiptStatusBadge status={item.status} />
            </header>
            <h3 className="proc-card__title">{item.supplier}</h3>
            <dl className="proc-card__meta">
                <div className="proc-card__meta-row"><dt>Purchase order</dt><dd>{item.purchase_order}</dd></div>
                <div className="proc-card__meta-row"><dt>Lines</dt><dd>{item.line_count}</dd></div>
                <div className="proc-card__meta-row"><dt>Quantity</dt><dd>{item.total_quantity}</dd></div>
                <div className="proc-card__meta-row"><dt>Received</dt><dd>{item.received_at ? new Date(item.received_at).toLocaleDateString() : "—"}</dd></div>
            </dl>
        </article>
    );
};

export default GoodsReceiptCard;