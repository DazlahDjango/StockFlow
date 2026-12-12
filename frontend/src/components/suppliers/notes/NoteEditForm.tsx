// frontend/src/components/suppliers/notes/NoteEditForm.tsx

import { useState } from "react";
import type { SupplierNote, SupplierNoteUpdatePayload, SupplierNoteVisibility } from "@/types/suppliers";
import { LuSave, LuX } from "react-icons/lu";

interface NoteEditFormProps {
    initialData: SupplierNote;
    onSubmit: (payload: SupplierNoteUpdatePayload) => void;
    onCancel: () => void;
    isSubmitting?: boolean;
    canSetRestricted?: boolean;
}

const VISIBILITY_OPTIONS: { value: SupplierNoteVisibility; label: string }[] = [
    { value: "internal", label: "Internal (All users)" },
    { value: "restricted", label: "Restricted (Admins only)" },
    { value: "finance", label: "Finance Only" },
];

const NoteEditForm = ({ initialData, onSubmit, onCancel, isSubmitting, canSetRestricted = false }: NoteEditFormProps) => {
    const [formData, setFormData] = useState<SupplierNoteUpdatePayload>({
        title: initialData.title,
        body: initialData.body,
        visibility: initialData.visibility,
        is_pinned: initialData.is_pinned,
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
        const { name, value, type } = e.target;
        const checked = (e.target as HTMLInputElement).checked;
        setFormData((prev) => ({
            ...prev,
            [name]: type === "checkbox" ? checked : value,
        }));
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSubmit(formData);
    };

    return (
        <form className="sup-form" onSubmit={handleSubmit}>
            <div className="sup-form__group">
                <label>Note Title</label>
                <input name="title" type="text" required value={formData.title || ""} onChange={handleChange} className="sup-input" />
            </div>

            <div className="sup-form__group">
                <label>Visibility</label>
                <select name="visibility" value={formData.visibility} onChange={handleChange} className="sup-input">
                    {VISIBILITY_OPTIONS.map(o => {
                        if (!canSetRestricted && o.value !== "internal") return null;
                        return <option key={o.value} value={o.value}>{o.label}</option>;
                    })}
                </select>
            </div>

            <div className="sup-form__group">
                <label>Note Content</label>
                <textarea name="body" required value={formData.body || ""} onChange={handleChange} className="sup-input sup-input--textarea" rows={5} />
            </div>

            <div className="sup-checkbox sup-mt-2">
                <input type="checkbox" name="is_pinned" checked={formData.is_pinned || false} onChange={handleChange} />
                <label>Pin this note to the top</label>
            </div>

            <div className="sup-form__actions">
                <button type="button" className="sup-btn sup-btn--secondary" onClick={onCancel} disabled={isSubmitting}>
                    <LuX size={16} /> Cancel
                </button>
                <button type="submit" className="sup-btn sup-btn--primary" disabled={isSubmitting}>
                    <LuSave size={16} /> {isSubmitting ? "Saving..." : "Save Changes"}
                </button>
            </div>
        </form>
    );
};

export default NoteEditForm;