// frontend/src/components/sales/policies/PolicyValueEditor.tsx

import { useState, useEffect } from "react";

interface PolicyValueEditorProps {
    value: Record<string, unknown>;
    onChange: (value: Record<string, unknown>) => void;
}

export const PolicyValueEditor = ({ value, onChange }: PolicyValueEditorProps) => {
    const [raw, setRaw] = useState(JSON.stringify(value, null, 2));
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        setRaw(JSON.stringify(value, null, 2));
    }, [value]);

    const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
        setRaw(e.target.value);
        try {
            const parsed = JSON.parse(e.target.value);
            setError(null);
            onChange(parsed);
        } catch (err) {
            setError("Invalid JSON format.");
        }
    };

    return (
        <div className="sls-form-field">
            <textarea className="sls-textarea sls-code-textarea" rows={8} value={raw} onChange={handleChange} spellCheck={false} />
            {error && <div className="sls-form-error">{error}</div>}
        </div>
    );
};

export default PolicyValueEditor;