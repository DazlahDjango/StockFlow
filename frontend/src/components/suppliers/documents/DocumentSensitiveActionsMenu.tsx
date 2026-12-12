// frontend/src/components/suppliers/documents/DocumentSensitiveActionsMenu.tsx

import { useState, useRef, useEffect } from "react";
import type { SupplierDocumentListItem } from "@/types/suppliers";
import { LuEllipsisVertical, LuCheck, LuBan, LuClock, LuRefreshCw, LuTrash2, LuDownload } from "react-icons/lu";

interface DocumentSensitiveActionsMenuProps {
    doc: SupplierDocumentListItem; // <-- Renamed from 'document'
    onApprove?: () => void;
    onReject?: () => void;
    onExpire?: () => void;
    onReplace?: () => void;
    onDelete?: () => void;
    onDownload?: () => void;
}

const DocumentSensitiveActionsMenu = ({
    doc,
    onApprove,
    onReject,
    onExpire,
    onReplace,
    onDelete,
    onDownload
}: DocumentSensitiveActionsMenuProps) => {
    const [isOpen, setIsOpen] = useState(false);
    const menuRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
                setIsOpen(false);
            }
        };
        window.document.addEventListener("mousedown", handleClickOutside); // <-- Use window.document or just document (now unshadowed)
        return () => window.document.removeEventListener("mousedown", handleClickOutside);
    }, []);

    return (
        <div className="sup-action-menu" ref={menuRef}>
            <button type="button" className="sup-icon-btn" onClick={() => setIsOpen(!isOpen)}>
                <LuEllipsisVertical size={16} />
            </button>

            {isOpen && (
                <div className="sup-action-menu__dropdown">
                    {doc.status === "pending" && onApprove && (
                        <button type="button" className="sup-action-menu__item" onClick={() => { onApprove(); setIsOpen(false); }}>
                            <LuCheck size={14} className="sup-text-success" /> Approve
                        </button>
                    )}
                    {doc.status === "pending" && onReject && (
                        <button type="button" className="sup-action-menu__item" onClick={() => { onReject(); setIsOpen(false); }}>
                            <LuBan size={14} className="sup-text-danger" /> Reject
                        </button>
                    )}
                    {doc.status === "approved" && onExpire && (
                        <button type="button" className="sup-action-menu__item" onClick={() => { onExpire(); setIsOpen(false); }}>
                            <LuClock size={14} className="sup-text-warning" /> Mark Expired
                        </button>
                    )}
                    {onReplace && (
                        <button type="button" className="sup-action-menu__item" onClick={() => { onReplace(); setIsOpen(false); }}>
                            <LuRefreshCw size={14} /> Replace File
                        </button>
                    )}
                    {onDownload && (
                        <button type="button" className="sup-action-menu__item" onClick={() => { onDownload(); setIsOpen(false); }}>
                            <LuDownload size={14} /> Download
                        </button>
                    )}
                    {onDelete && (
                        <button type="button" className="sup-action-menu__item sup-text-danger" onClick={() => { onDelete(); setIsOpen(false); }}>
                            <LuTrash2 size={14} /> Delete
                        </button>
                    )}
                </div>
            )}
        </div>
    );
};

export default DocumentSensitiveActionsMenu;