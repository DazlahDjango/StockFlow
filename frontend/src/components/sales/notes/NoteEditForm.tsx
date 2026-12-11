// frontend/src/components/sales/notes/NoteEditForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useSalesNotes } from "@/hooks/sales";
import type { SalesNote, SalesNoteUpdatePayload, SalesNoteType, SalesNoteVisibility } from "@/types/sales";

interface NoteEditFormProps {
    tenantSlug: string;
    note: SalesNote;
    onSuccess: () => void;
    onCancel: () => void;
}

export const NoteEditForm = ({ tenantSlug, note, onSuccess, onCancel }: NoteEditFormProps) => {
    const { update } = useSalesNotes(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isDirty, setIsDirty] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<SalesNoteUpdatePayload>({
        title: note.title,
        body: note.body,
        note_type: note.note_type,
        visibility: note.visibility,
    });

    const handleChange = (field: keyof SalesNoteUpdatePayload, value: string) => {
        setFormData((prev) => ({ ...prev, [field]: value }));
        setIsDirty(true);
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            await update(note.id, formData);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to update note.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}
            <SalesFormField label="Title">
                <input type="text" className="sls-input" value={formData.title} onChange={(e) => handleChange("title", e.target.value)} />
            </SalesFormField>
            <SalesFormField label="Body" required>
                <textarea className="sls-textarea" rows={5} required value={formData.body} onChange={(e) => handleChange("body", e.target.value)} />
            </SalesFormField>
            <div className="sls-form-row">
                <SalesFormField label="Type">
                    <select className="sls-select" value={formData.note_type} onChange={(e) => handleChange("note_type", e.target.value as SalesNoteType)}>
                        <option value="internal">Internal</option>
                        <option value="customer_facing">Customer Facing</option>
                        <option value="system">System</option>
                        <option value="follow_up">Follow Up</option>
                    </select>
                </SalesFormField>
                <SalesFormField label="Visibility">
                    <select className="sls-select" value={formData.visibility} onChange={(e) => handleChange("visibility", e.target.value as SalesNoteVisibility)}>
                        <option value="private">Private</option>
                        <option value="team">Team</option>
                        <option value="tenant">Tenant</option>
                    </select>
                </SalesFormField>
            </div>
            <SalesFormActions submitLabel="Save Note" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={isDirty} />
        </form>
    );
};

export default NoteEditForm;