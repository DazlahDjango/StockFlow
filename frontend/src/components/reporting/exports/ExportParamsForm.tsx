// frontend/src/components/reporting/exports/ExportParamsForm.tsx

import { useState } from "react";
import { Plus, X } from "lucide-react";

export interface ExportParamsFormProps {
    params: Record<string, unknown>;
    onChange: (params: Record<string, unknown>) => void;
    className?: string;
}

const ExportParamsForm = ({ params, onChange, className = "" }: ExportParamsFormProps) => {
    const [keyInput, setKeyInput] = useState("");
    const [valueInput, setValueInput] = useState("");
    const entries = Object.entries(params);

    const addEntry = () => {
        const key = keyInput.trim();
        if (!key) return;
        const value = valueInput.trim();
        const parsed = value === "" ? "" : /^-?\d+(\.\d+)?$/.test(value) ? Number(value) : value === "true" ? true : value === "false" ? false : value;
        onChange({ ...params, [key]: parsed });
        setKeyInput("");
        setValueInput("");
    };

    const removeEntry = (key: string) => {
        const next = { ...params };
        delete next[key];
        onChange(next);
    };

    return (
        <div className={`rpt-export-params ${className}`.trim()}>
            {entries.length > 0 && (
                <ul className="rpt-export-params__list">
                    {entries.map(([key, value]) => (
                        <li key={key} className="rpt-export-params__row">
                            <span className="rpt-export-params__key">{key}</span>
                            <span className="rpt-export-params__value">{String(value)}</span>
                            <button type="button" className="rpt-icon-btn" onClick={() => removeEntry(key)} aria-label={`Remove ${key}`}>
                                <X size={14} />
                            </button>
                        </li>
                    ))}
                </ul>
            )}
            <div className="rpt-export-params__input-row">
                <input
                    type="text"
                    className="rpt-input"
                    placeholder="Parameter name"
                    value={keyInput}
                    onChange={(e) => setKeyInput(e.target.value)}
                    aria-label="Parameter name"
                />
                <input
                    type="text"
                    className="rpt-input"
                    placeholder="Value"
                    value={valueInput}
                    onChange={(e) => setValueInput(e.target.value)}
                    aria-label="Parameter value"
                />
                <button type="button" className="rpt-btn rpt-btn--secondary rpt-btn--sm" onClick={addEntry} disabled={!keyInput.trim()}>
                    <Plus size={14} />
                    <span>Add</span>
                </button>
            </div>
        </div>
    );
};

export default ExportParamsForm;