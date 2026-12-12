import type { SupplierOrderReference } from "@/types/procurement";
import { ReferenceCell, SupplierReferenceBadge } from "@/components/procurement/common";

interface SupplierReferenceCardProps {
    item: SupplierOrderReference;
    onSelect?: (id: string) => void;
}

export const SupplierReferenceCard = ({ item, onSelect }: SupplierReferenceCardProps) => {
    return (
        <article className="proc-card" onClick={() => onSelect?.(item.id)}>
            <header className="proc-card__header">
                <ReferenceCell reference={item.reference} />
                <SupplierReferenceBadge status={item.status} />
            </header>
            <h3 className="proc-card__title">{item.supplier}</h3>
            <dl className="proc-card__meta">
                <div className="proc-card__meta-row"><dt>Purchase order</dt><dd>{item.purchase_order}</dd></div>
                <div className="proc-card__meta-row"><dt>Created</dt><dd>{new Date(item.created_at).toLocaleDateString()}</dd></div>
            </dl>
        </article>
    );
};

export default SupplierReferenceCard;