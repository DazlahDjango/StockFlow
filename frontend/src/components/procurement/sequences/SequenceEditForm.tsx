import { useEffect, useState } from "react";
import type { SequenceResetPolicy, SequenceUpdateInput } from "@/types/procurement";
import { useSequenceDetail, useSequences } from "@/hooks/procurement";
import { SEQUENCE_RESET_POLICY_LABELS } from "@/constants/custom/procurement";

interface SequenceEditFormProps {
    tenantSlug: string;
    sequenceId: string;
    onSaved?: () => void;
    onCancel?: () => void;
}

const POLICY_OPTIONS = Object.entries(SEQUENCE_RESET_POLICY_LABELS) as Array<[SequenceResetPolicy, string]>;

export const SequenceEditForm = ({ tenantSlug, sequenceId, onSaved, onCancel }: SequenceEditFormProps) => {
    const { item, loading, error, fetchDetail, mutationLoading } = useSequenceDetail();
    const { update, mutationError } = useSequences();
    const [name, setName] = useState("");
    const [prefix, setPrefix] = useState("");
    const [padding, setPadding] = useState(6);
    const [step, setStep] = useState(1);
    const [resetPolicy, setResetPolicy] = useState<SequenceResetPolicy>("never");
    const [initialized, setInitialized] = useState(false);

    useEffect(() => {
        if (!tenantSlug || !sequenceId) {
            return;
        }
        fetchDetail(tenantSlug, sequenceId).catch(() => undefined);
    }, [tenantSlug, sequenceId, fetchDetail]);

    useEffect(() => {
        if (item && !initialized) {
            setName(item.name);
            setPrefix(item.prefix);
            setPadding(item.padding);
            setStep(item.step);
            setResetPolicy(item.reset_policy);
            setInitialized(true);
        }
    }, [item, initialized]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        const payload: SequenceUpdateInput = {
            name: name.trim(),
            prefix: prefix.trim().toUpperCase(),
            padding,
            step,
            reset_policy: resetPolicy,
        };
        try {
            await update(tenantSlug, sequenceId, payload);
            onSaved?.();
        } catch {
            // surfaced via mutationError
        }
    };

    if (loading && !item) {
        return <div className="proc-form__loading">Loading sequence...</div>;
    }
    if (error) {
        return <div className="proc-form__error">{error.message}</div>;
    }

    return (
        <form className="proc-form" onSubmit={handleSubmit}>
            <div className="proc-form__grid">
                <label className="proc-field">
                    <span className="proc-field__label">Name</span>
                    <input type="text" className="proc-input" value={name} onChange={(event) => setName(event.target.value)} />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Prefix</span>
                    <input type="text" className="proc-input" value={prefix} onChange={(event) => setPrefix(event.target.value.toUpperCase())} maxLength={16} />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Padding</span>
                    <input type="number" min={1} max={12} className="proc-input" value={padding} onChange={(event) => setPadding(Number(event.target.value))} />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Step</span>
                    <input type="number" min={1} className="proc-input" value={step} onChange={(event) => setStep(Number(event.target.value))} />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Reset policy</span>
                    <select className="proc-select" value={resetPolicy} onChange={(event) => setResetPolicy(event.target.value as SequenceResetPolicy)}>
                        {POLICY_OPTIONS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                    </select>
                </label>
            </div>
            {mutationError ? <p className="proc-form__error">{mutationError.message}</p> : null}
            <div className="proc-form__actions">
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="proc-btn proc-btn--primary" disabled={mutationLoading || !item}>
                    {mutationLoading ? "Saving..." : "Save changes"}
                </button>
            </div>
        </form>
    );
};

export default SequenceEditForm;