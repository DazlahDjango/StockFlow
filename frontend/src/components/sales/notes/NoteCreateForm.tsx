// frontend/src/components/sales/notes/NoteCreateForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useSalesNotes } from "@/hooks/sales";
import type { SalesNoteCreatePayload, SalesNoteType, SalesNoteVisibility } from "@/types/sales";

interface NoteCreateFormProps {
    tenantSlug: string;
    orderId?: string;
    customerId?: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const NoteCreateForm = ({ tenantSlug, orderId, customerId, onSuccess, onCancel }: NoteCreateFormProps) => {
    const { create } = useSalesNotes(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<SalesNoteCreatePayload>({
        order_id: orderId,
        customer_id: customerId,
        note_type: "internal",
        visibility: "team",
        title: "",
        body: "",
    });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            await create(formData);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to create note.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}
            <SalesFormField label="Title">
                <input type="text" className="sls-input" value={formData.title} onChange={(e) => setFormData({ ...formData, title: e.target.value })} />
            </SalesFormField>
            <SalesFormField label="Body" required>
                <textarea className="sls-textarea" rows={5} required value={formData.body} onChange={(e) => setFormData({ ...formData, body: e.target.value })} />
            </SalesFormField>
            <div className="sls-form-row">
                <SalesFormField label="Type">
                    <select className="sls-select" value={formData.note_type} onChange={(e) => setFormData({ ...formData, note_type: e.target.value as SalesNoteType })}>
                        <option value="internal">Internal</option>
                        <option value="customer_facing">Customer Facing</option>
                        <option value="system">System</option>
                        <option value="follow_up">Follow Up</option>
                    </select>
                </SalesFormField>
                <SalesFormField label="Visibility">
                    <select className="sls-select" value={formData.visibility} onChange={(e) => setFormData({ ...formData, visibility: e.target.value as SalesNoteVisibility })}>
                        <option value="private">Private</option>
                        <option value="team">Team</option>
                        <option value="tenant">Tenant</option>
                    </select>
                </SalesFormField>
            </div>
            <SalesFormActions submitLabel="Create Note" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={formData.body.length > 0} />
        </form>
    );
};

export default NoteCreateForm;