import type { PurchaseRequestListItem } from "@/types/procurement";
import { CurrencyAmount } from "@/components/procurement/common";
import PurchaseRequestStatusBadge from "./PurchaseRequestStatusBadge";
import ReferenceCell from "../common/ReferenceCell";

interface PurchaseRequestCardProps {
    item: PurchaseRequestListItem;
    onSelect?: (id: string) => void;
}

export const PurchaseRequestCard = ({ item, onSelect }: PurchaseRequestCardProps) => {
    return (
        <article className="proc-card" onClick={() => onSelect?.(item.id)}>
            <header className="proc-card__header">
                <ReferenceCell reference={item.reference} />
                <PurchaseRequestStatusBadge status={item.status} />
            </header>
            <h3 className="proc-card__title">{item.title}</h3>
            <dl className="proc-card__meta">
                <div className="proc-card__meta-row"><dt>Lines</dt><dd>{item.line_count}</dd></div>
                <div className="proc-card__meta-row"><dt>Quantity</dt><dd>{item.total_quantity}</dd></div>
                <div className="proc-card__meta-row"><dt>Estimated</dt><dd><CurrencyAmount amount={item.estimated_total} currency={item.currency} /></dd></div>
                <div className="proc-card__meta-row"><dt>Updated</dt><dd>{new Date(item.updated_at).toLocaleDateString()}</dd></div>
            </dl>
        </article>
    );
};

export default PurchaseRequestCard;