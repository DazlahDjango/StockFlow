// frontend/src/components/suppliers/notes/NoteVisibilityChanger.tsx

import { useState } from "react";
import type { SupplierNoteVisibility } from "@/types/suppliers";

interface NoteVisibilityChangerProps {
    currentVisibility: SupplierNoteVisibility;
    onChange: (visibility: SupplierNoteVisibility) => void;
    isLoading?: boolean;
}

const NoteVisibilityChanger = ({ currentVisibility, onChange, isLoading }: NoteVisibilityChangerProps) => {
    const [value, setValue] = useState<SupplierNoteVisibility>(currentVisibility);

    const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
        const newVal = e.target.value as SupplierNoteVisibility;
        setValue(newVal);
        onChange(newVal);
    };

    return (
        <select className="sup-input sup-input--sm" value={value} onChange={handleChange} disabled={isLoading}>
            <option value="internal">Internal</option>
            <option value="restricted">Restricted</option>
            <option value="finance">Finance Only</option>
        </select>
    );
};

export default NoteVisibilityChanger;