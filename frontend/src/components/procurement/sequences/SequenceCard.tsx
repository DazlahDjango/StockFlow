import type { Sequence } from "@/types/procurement";
import { sequenceResetPolicyLabel, sequenceScopeLabel } from "@/utils/procurement";

interface SequenceCardProps {
    item: Sequence;
    onSelect?: (id: string) => void;
}

export const SequenceCard = ({ item, onSelect }: SequenceCardProps) => {
    return (
        <article className="proc-card" onClick={() => onSelect?.(item.id)}>
            <header className="proc-card__header">
                <span className="proc-card__eyebrow">{sequenceScopeLabel(item.scope)}</span>
                <span className={`proc-badge proc-badge--${item.is_active ? "success" : "neutral"}`.trim()}>{item.is_active ? "Active" : "Inactive"}</span>
            </header>
            <h3 className="proc-card__title">{item.name}</h3>
            <dl className="proc-card__meta">
                <div className="proc-card__meta-row"><dt>Prefix</dt><dd><code className="proc-reference-cell__code">{item.prefix}</code></dd></div>
                <div className="proc-card__meta-row"><dt>Next</dt><dd>{String(item.next_value).padStart(item.padding, "0")}</dd></div>
                <div className="proc-card__meta-row"><dt>Reset</dt><dd>{sequenceResetPolicyLabel(item.reset_policy)}</dd></div>
            </dl>
        </article>
    );
};

export default SequenceCard;