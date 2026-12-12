import { useEffect } from "react";
import { Plus, Trash2 } from "lucide-react";
import { useSupplierOrderReferences } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import { ProcurementEmptyState, SupplierReferenceBadge } from "@/components/procurement/common";

interface PurchaseOrderSupplierReferencesPanelProps {
    orderId: string;
    onCreate?: () => void;
    onDelete?: (referenceId: string) => void;
}

export const PurchaseOrderSupplierReferencesPanel = ({ orderId, onCreate, onDelete }: PurchaseOrderSupplierReferencesPanelProps) => {
    const { tenantSlug } = useProcurementContext();
    const { items, fetchList, loading, error, isEmpty } = useSupplierOrderReferences();

    useEffect(() => {
        if (!tenantSlug || !orderId) {
            return;
        }
        fetchList(tenantSlug, { purchase_order: orderId }).catch(() => undefined);
    }, [tenantSlug, orderId, fetchList]);

    return (
        <section className="proc-supplier-refs">
            <header className="proc-supplier-refs__header">
                <h3 className="proc-supplier-refs__title">Supplier references</h3>
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onCreate}>
                    <Plus size={14} /> Add reference
                </button>
            </header>
            {loading ? <p className="proc-supplier-refs__loading">Loading references...</p> : null}
            {error ? <p className="proc-supplier-refs__error">{error.message}</p> : null}
            {isEmpty ? (
                <ProcurementEmptyState title="No supplier references" description="Attach supplier-facing references to this order." />
            ) : (
                <ul className="proc-supplier-refs__list">
                    {items.map((item) => (
                        <li key={item.id} className="proc-supplier-refs__item">
                            <code className="proc-supplier-refs__reference">{item.reference}</code>
                            <SupplierReferenceBadge status={item.status} />
                            <button type="button" className="proc-supplier-refs__remove" onClick={() => onDelete?.(item.id)} aria-label="Remove reference">
                                <Trash2 size={14} />
                            </button>
                        </li>
                    ))}
                </ul>
            )}
        </section>
    );
};

export default PurchaseOrderSupplierReferencesPanel;