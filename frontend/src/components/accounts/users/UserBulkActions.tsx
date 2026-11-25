import React from "react";
import { LuTrash2, LuUserCheck, LuUserX } from "react-icons/lu";

interface UserBulkActionsProps {
    selectedCount: number;
    onActivate: () => void;
    onDeactivate: () => void;
    onDelete: () => void;
    onClear: () => void;
}

const UserBulkActions: React.FC<UserBulkActionsProps> = ({
    selectedCount,
    onActivate,
    onDeactivate,
    onDelete,
    onClear,
}) => {
    if (selectedCount === 0) return null;

    return (
        <div className="acc-bulk-actions-bar">
            <span className="acc-bulk-count">{selectedCount} user{selectedCount > 1 ? "s" : ""} selected</span>
            <div className="acc-bulk-buttons">
                <button className="acc-btn-secondary acc-btn-sm" onClick={onActivate}>
                    <LuUserCheck size={16} /> Activate
                </button>
                <button className="acc-btn-secondary acc-btn-sm" onClick={onDeactivate}>
                    <LuUserX size={16} /> Deactivate
                </button>
                <button className="acc-btn-danger acc-btn-sm" onClick={onDelete}>
                    <LuTrash2 size={16} /> Delete
                </button>
            </div>
            <button className="acc-btn-text acc-bulk-clear" onClick={onClear}>
                Cancel
            </button>
        </div>
    );
};

export default UserBulkActions;