// frontend/src/components/suppliers/suppliers/SupplierMetadataEditor.tsx

import { useState } from "react";

interface SupplierMetadataEditorProps {
    metadata: Record<string, unknown>;
    onSave: (metadata: Record<string, string>) => void;
    isSaving?: boolean;
}

const SupplierMetadataEditor = ({ metadata, onSave, isSaving }: SupplierMetadataEditorProps) => {
    const [jsonStr, setJsonStr] = useState(JSON.stringify(metadata, null, 2));
    const [error, setError] = useState<string | null>(null);

    const handleSave = () => {
        try {
            const parsed = JSON.parse(jsonStr);
            onSave(parsed);
            setError(null);
        } catch {
            setError("Invalid JSON format");
        }
    };

    return (
        <div className="sup-metadata-editor">
            <textarea
                className="sup-input sup-input--textarea"
                rows={10}
                value={jsonStr}
                onChange={(e) => setJsonStr(e.target.value)}
            />
            {error && <span className="sup-text-danger sup-mt-2">{error}</span>}
            <div className="sup-mt-4">
                <button className="sup-btn sup-btn--primary" onClick={handleSave} disabled={isSaving}>
                    {isSaving ? "Saving..." : "Save Metadata"}
                </button>
            </div>
        </div>
    );
};

export default SupplierMetadataEditor;