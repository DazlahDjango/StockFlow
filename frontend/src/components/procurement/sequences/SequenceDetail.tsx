import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Pencil, RotateCcw, Power, PowerOff, Trash2 } from "lucide-react";
import { useProcurementScope, useSequenceDetail, useSequences } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import { ProcurementEmptyState } from "@/components/procurement/common";
import { sequenceResetPolicyLabel, sequenceScopeLabel } from "@/utils/procurement";
import SequencePreview from "./SequencePreview";
import SequenceResetDialog from "./SequenceResetDialog";
import SequenceToggleDialog from "./SequenceToggleDialog";

interface SequenceDetailProps {
    sequenceId: string;
    onEdit?: () => void;
    onDelete?: () => void;
}

export const SequenceDetail = ({ sequenceId, onEdit, onDelete }: SequenceDetailProps) => {
    const navigate = useNavigate();
    const { tenantSlug } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { item, loading, error, fetchDetail, resetDetail, update } = useSequenceDetail();
    const { reset: resetSequence } = useSequences();
    const [resetOpen, setResetOpen] = useState(false);
    const [toggleOpen, setToggleOpen] = useState(false);

    useEffect(() => {
        if (!tenantSlug || !sequenceId) {
            return;
        }
        fetchDetail(tenantSlug, sequenceId).catch(() => undefined);
        return () => {
            resetDetail();
        };
    }, [tenantSlug, sequenceId, fetchDetail, resetDetail]);

    const handleReset = useCallback(async () => {
        if (!tenantSlug || !sequenceId) {
            return;
        }
        try {
            await resetSequence(tenantSlug, sequenceId);
            setResetOpen(false);
        } catch {
            // surfaced via mutationError
        }
    }, [tenantSlug, sequenceId, resetSequence]);

    const handleToggle = useCallback(async () => {
        if (!tenantSlug || !sequenceId || !item) {
            return;
        }
        try {
            await update(tenantSlug, sequenceId, { is_active: !item.is_active });
            setToggleOpen(false);
        } catch {
            // surfaced via mutationError
        }
    }, [tenantSlug, sequenceId, item, update]);

    const isActive = useMemo(() => item?.is_active ?? false, [item]);

    if (!isReady) {
        return null;
    }
    if (loading && !item) {
        return <div className="proc-detail__loading">Loading sequence...</div>;
    }
    if (error) {
        return <div className="proc-detail__error">{error.message}</div>;
    }
    if (!item) {
        return (
            <ProcurementEmptyState
                title="Sequence not found"
                description="The sequence could not be loaded."
                action={<button type="button" className="proc-btn proc-btn--primary" onClick={() => navigate(`/t/${tenantSlug}/procurement/sequences`)}>Back to list</button>}
            />
        );
    }

    return (
        <section className="proc-detail">
            <header className="proc-detail__header">
                <div className="proc-detail__title-wrap">
                    <span className="proc-detail__eyebrow">{sequenceScopeLabel(item.scope)}</span>
                    <span className={`proc-badge proc-badge--${isActive ? "success" : "neutral"}`.trim()}>{isActive ? "Active" : "Inactive"}</span>
                    <h2 className="proc-detail__title">{item.name}</h2>
                </div>
                <div className="proc-detail__actions">
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={onEdit}><Pencil size={14} /> Edit</button>
                    <button type="button" className="proc-btn proc-btn--warning" onClick={() => setResetOpen(true)}><RotateCcw size={14} /> Reset</button>
                    <button type="button" className={`proc-btn ${isActive ? "proc-btn--danger" : "proc-btn--primary"}`.trim()} onClick={() => setToggleOpen(true)}>
                        {isActive ? <><PowerOff size={14} /> Disable</> : <><Power size={14} /> Enable</>}
                    </button>
                    <button type="button" className="proc-btn proc-btn--danger" onClick={onDelete}><Trash2 size={14} /> Delete</button>
                </div>
            </header>
            <dl className="proc-detail__meta">
                <div className="proc-detail__meta-item"><dt>Prefix</dt><dd><code className="proc-reference-cell__code">{item.prefix}</code></dd></div>
                <div className="proc-detail__meta-item"><dt>Padding</dt><dd>{item.padding}</dd></div>
                <div className="proc-detail__meta-item"><dt>Step</dt><dd>{item.step}</dd></div>
                <div className="proc-detail__meta-item"><dt>Next value</dt><dd>{item.next_value}</dd></div>
                <div className="proc-detail__meta-item"><dt>Reset policy</dt><dd>{sequenceResetPolicyLabel(item.reset_policy)}</dd></div>
                <div className="proc-detail__meta-item"><dt>Last reset</dt><dd>{item.last_reset_at ? new Date(item.last_reset_at).toLocaleString() : "—"}</dd></div>
            </dl>
            <SequencePreview sequence={item} />
            <SequenceResetDialog open={resetOpen} onConfirm={handleReset} onCancel={() => setResetOpen(false)} />
            <SequenceToggleDialog open={toggleOpen} currentlyActive={isActive} onConfirm={handleToggle} onCancel={() => setToggleOpen(false)} />
        </section>
    );
};

export default SequenceDetail;