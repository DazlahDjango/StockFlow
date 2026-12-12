import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Pencil, Trash2 } from "lucide-react";
import { useSupplierOrderReferenceDetail, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import { ProcurementEmptyState, ReferenceCell, SupplierReferenceBadge } from "@/components/procurement/common";

interface SupplierReferenceDetailProps {
    referenceId: string;
    onEdit?: () => void;
    onDelete?: () => void;
}

export const SupplierReferenceDetail = ({ referenceId, onEdit, onDelete }: SupplierReferenceDetailProps) => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { item, loading, error, fetchDetail, reset } = useSupplierOrderReferenceDetail();

    useEffect(() => {
        if (!tenantSlug || !referenceId) {
            return;
        }
        fetchDetail(tenantSlug, referenceId).catch(() => undefined);
        return () => {
            reset();
        };
    }, [tenantSlug, referenceId, fetchDetail, reset]);

    if (!isReady) {
        return null;
    }
    if (loading && !item) {
        return <div className="proc-detail__loading">Loading supplier reference...</div>;
    }
    if (error) {
        return <div className="proc-detail__error">{error.message}</div>;
    }
    if (!item) {
        return (
            <ProcurementEmptyState
                title="Reference not found"
                description="The supplier reference could not be loaded."
                action={<button type="button" className="proc-btn proc-btn--primary" onClick={() => navigate(`/t/${tenantSlug}/procurement/supplier-references`)}>Back to list</button>}
            />
        );
    }

    return (
        <section className="proc-detail">
            <header className="proc-detail__header">
                <div className="proc-detail__title-wrap">
                    <ReferenceCell reference={item.reference} />
                    <SupplierReferenceBadge status={item.status} />
                    <h2 className="proc-detail__title">{item.supplier}</h2>
                </div>
                <div className="proc-detail__actions">
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={onEdit}><Pencil size={14} /> Edit</button>
                    <button type="button" className="proc-btn proc-btn--danger" onClick={onDelete}><Trash2 size={14} /> Delete</button>
                </div>
            </header>
            <dl className="proc-detail__meta">
                <div className="proc-detail__meta-item"><dt>Purchase order</dt><dd>{item.purchase_order}</dd></div>
                <div className="proc-detail__meta-item"><dt>Supplier</dt><dd>{item.supplier}</dd></div>
                <div className="proc-detail__meta-item"><dt>Status</dt><dd>{item.status}</dd></div>
                <div className="proc-detail__meta-item"><dt>Created</dt><dd>{new Date(item.created_at).toLocaleString()}</dd></div>
                <div className="proc-detail__meta-item"><dt>Updated</dt><dd>{new Date(item.updated_at).toLocaleString()}</dd></div>
            </dl>
            {item.notes ? <p className="proc-detail__notes">{item.notes}</p> : null}
        </section>
    );
};

export default SupplierReferenceDetail;