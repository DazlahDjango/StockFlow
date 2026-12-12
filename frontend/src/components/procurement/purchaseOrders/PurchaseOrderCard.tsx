import type { PurchaseOrderListItem } from "@/types/procurement";
import { CurrencyAmount, ReferenceCell } from "@/components/procurement/common";
import PurchaseOrderStatusBadge from "./PurchaseOrderStatusBadge";

interface PurchaseOrderCardProps {
    item: PurchaseOrderListItem;
    onSelect?: (id: string) => void;
}

export const PurchaseOrderCard = ({ item, onSelect }: PurchaseOrderCardProps) => {
    return (
        <article className="proc-card" onClick={() => onSelect?.(item.id)}>
            <header className="proc-card__header">
                <ReferenceCell reference={item.reference} />
                <PurchaseOrderStatusBadge status={item.status} />
            </header>
            <h3 className="proc-card__title">{item.supplier}</h3>
            <dl className="proc-card__meta">
                <div className="proc-card__meta-row"><dt>Priority</dt><dd>{item.priority}</dd></div>
                <div className="proc-card__meta-row"><dt>Lines</dt><dd>{item.line_count}</dd></div>
                <div className="proc-card__meta-row"><dt>Received</dt><dd>{item.received_quantity}</dd></div>
                <div className="proc-card__meta-row"><dt>Total</dt><dd><CurrencyAmount amount={item.order_total} currency={item.currency} /></dd></div>
                <div className="proc-card__meta-row"><dt>Delivery</dt><dd>{item.expected_delivery_date ?? "—"}</dd></div>
            </dl>
        </article>
    );
};

export default PurchaseOrderCard;