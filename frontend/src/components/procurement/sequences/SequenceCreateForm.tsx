import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { SequenceInput, SequenceResetPolicy, SequenceScope } from "@/types/procurement";
import { useSequences } from "@/hooks/procurement";
import { SEQUENCE_RESET_POLICY_LABELS, SEQUENCE_SCOPE_LABELS } from "@/constants/custom/procurement";

interface SequenceCreateFormProps {
    tenantSlug: string;
    onCreated?: (id: string) => void;
    onCancel?: () => void;
}

const SCOPE_OPTIONS = Object.entries(SEQUENCE_SCOPE_LABELS) as Array<[SequenceScope, string]>;
const POLICY_OPTIONS = Object.entries(SEQUENCE_RESET_POLICY_LABELS) as Array<[SequenceResetPolicy, string]>;

export const SequenceCreateForm = ({ tenantSlug, onCreated, onCancel }: SequenceCreateFormProps) => {
    const navigate = useNavigate();
    const { create, mutationLoading, mutationError } = useSequences();
    const [scope, setScope] = useState<SequenceScope>("purchase_order");
    const [name, setName] = useState("");
    const [prefix, setPrefix] = useState("PO");
    const [padding, setPadding] = useState(6);
    const [step, setStep] = useState(1);
    const [resetPolicy, setResetPolicy] = useState<SequenceResetPolicy>("never");
    const [localError, setLocalError] = useState<string | null>(null);

    const canSubmit = useMemo(() => name.trim().length > 0 && prefix.trim().length > 0, [name, prefix]);

    const handleSubmit = async (event: React.FormEvent) => {
        event.preventDefault();
        setLocalError(null);
        if (!canSubmit) {
            setLocalError("Name and prefix are required.");
            return;
        }
        const payload: SequenceInput = {
            scope,
            name: name.trim(),
            prefix: prefix.trim().toUpperCase(),
            padding,
            step,
            reset_policy: resetPolicy,
        };
        try {
            const result = await create(tenantSlug, payload);
            if (onCreated) {
                onCreated(result.id);
            } else {
                navigate(`/t/${tenantSlug}/procurement/sequences/${result.id}`);
            }
        } catch {
            // surfaced via mutationError
        }
    };

    return (
        <form className="proc-form" onSubmit={handleSubmit}>
            <div className="proc-form__grid">
                <label className="proc-field">
                    <span className="proc-field__label">Scope</span>
                    <select className="proc-select" value={scope} onChange={(event) => setScope(event.target.value as SequenceScope)}>
                        {SCOPE_OPTIONS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                    </select>
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Name</span>
                    <input type="text" className="proc-input" value={name} onChange={(event) => setName(event.target.value)} required />
                </label>
                <label className="proc-field">
                    <span className="proc-field__label">Prefix</span>
                    <input type="text" className="proc-input" value={prefix} onChange={(event) => setPrefix(event.target.value.toUpperCase())} maxLength={16} required />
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
            {localError ? <p className="proc-form__error">{localError}</p> : null}
            {mutationError ? <p className="proc-form__error">{mutationError.message}</p> : null}
            <div className="proc-form__actions">
                <button type="button" className="proc-btn proc-btn--ghost" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="proc-btn proc-btn--primary" disabled={mutationLoading || !canSubmit}>
                    {mutationLoading ? "Creating..." : "Create sequence"}
                </button>
            </div>
        </form>
    );
};

export default SequenceCreateForm;