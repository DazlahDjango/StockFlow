// frontend/src/components/sales/notes/NoteCard.tsx

import { Pin, PinOff, Pencil, Trash2 } from "lucide-react";
import { SalesStatusTag, SalesScopeGuard } from "../common";
import { NoteVisibilityBadge } from "./NoteVisibilityBadge";
import type { SalesNoteListItem } from "@/types/sales";

interface NoteCardProps {
    note: SalesNoteListItem;
    onEdit: (id: string) => void;
    onDelete: (id: string) => void;
    onPinToggle: (id: string, isPinned: boolean) => void;
}

export const NoteCard = ({ note, onEdit, onDelete, onPinToggle }: NoteCardProps) => {
    return (
        <div className={`sls-card sls-note-card ${note.pinned ? "sls-note-pinned" : ""}`}>
            <div className="sls-card-header">
                <div className="sls-card-title-group">
                    <h4 className="sls-card-title">{note.title || "Untitled Note"}</h4>
                    <div className="sls-flex sls-gap-2 sls-items-center sls-mt-2">
                        <SalesStatusTag descriptor={{ label: note.note_type.replace(/_/g, " "), tone: "info" }} size="sm" />
                        <NoteVisibilityBadge visibility={note.visibility} />
                    </div>
                </div>
                <button className="sls-icon-btn" onClick={() => onPinToggle(note.id, !note.pinned)} title={note.pinned ? "Unpin" : "Pin"}>
                    {note.pinned ? <PinOff size={16} /> : <Pin size={16} />}
                </button>
            </div>

            <div className="sls-card-body">
                <p className="sls-text-sm sls-text-secondary sls-line-clamp-3">{note.title || "No content"}</p>
                <p className="sls-text-xs sls-text-muted sls-mt-2">{new Date(note.created_at).toLocaleString()}</p>
            </div>

            <div className="sls-card-actions">
                <SalesScopeGuard permissions={["sales.note.edit"]}>
                    <button className="sls-icon-btn" onClick={() => onEdit(note.id)} title="Edit"><Pencil size={14} /></button>
                </SalesScopeGuard>
                <SalesScopeGuard permissions={["sales.note.delete"]}>
                    <button className="sls-icon-btn sls-text-danger" onClick={() => onDelete(note.id)} title="Delete"><Trash2 size={14} /></button>
                </SalesScopeGuard>
            </div>
        </div>
    );
};

export default NoteCard;