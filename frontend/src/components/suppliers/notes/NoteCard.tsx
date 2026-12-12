// frontend/src/components/suppliers/notes/NoteCard.tsx

import type { SupplierNoteListItem } from "@/types/suppliers";
import NoteVisibilityBadge from "./NoteVisibilityBadge";
import { formatSupplierDateTime } from "@/utils/suppliers";
import { LuPin, LuPencil, LuTrash2 } from "react-icons/lu";

interface NoteCardProps {
    note: SupplierNoteListItem;
    onClick?: () => void;
    onEdit?: () => void;
    onDelete?: () => void;
}

const NoteCard = ({ note, onClick, onEdit, onDelete }: NoteCardProps) => {
    return (
        <div className={`sup-card sup-card--note ${onClick ? "sup-card--interactive" : ""} ${note.is_pinned ? "sup-card--pinned" : ""}`} onClick={onClick}>
            <div className="sup-card__header">
                <div className="sup-card__title-group">
                    <div className="sup-flex-align-center sup-gap-2">
                        {note.is_pinned && <LuPin size={14} className="sup-text-primary" />}
                        <span className="sup-card__title">{note.title}</span>
                    </div>
                    <div className="sup-flex-align-center sup-gap-2 sup-mt-2">
                        <NoteVisibilityBadge visibility={note.visibility} />
                        <span className="sup-text-muted sup-text-sm">{formatSupplierDateTime(note.created_at)}</span>
                    </div>
                </div>
                <div className="sup-table__actions">
                    {onEdit && (
                        <button type="button" className="sup-icon-btn" onClick={(e) => { e.stopPropagation(); onEdit(); }} title="Edit">
                            <LuPencil size={14} />
                        </button>
                    )}
                    {onDelete && (
                        <button type="button" className="sup-icon-btn sup-text-danger" onClick={(e) => { e.stopPropagation(); onDelete(); }} title="Delete">
                            <LuTrash2 size={14} />
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
};

export default NoteCard;