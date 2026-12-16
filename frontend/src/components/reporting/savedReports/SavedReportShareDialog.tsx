// frontend/src/components/reporting/savedReports/SavedReportShareDialog.tsx

import { useState } from "react";
import { X, Share2 } from "lucide-react";
import type { SavedReport } from "@/types/reporting";

export interface SavedReportShareDialogProps {
    open: boolean;
    slug: string;
    report: SavedReport | null;
    loading?: boolean;
    onConfirm: (roles: string[] | null) => void;
    onCancel: () => void;
    className?: string;
}

const SavedReportShareDialog = ({ open, report, loading = false, onConfirm, onCancel, className = "" }: SavedReportShareDialogProps) => {
    const [roleInput, setRoleInput] = useState("");
    const [roles, setRoles] = useState<string[]>(report?.shared_with_roles ?? []);

    if (!open || !report) return null;

    const addRole = () => {
        const trimmed = roleInput.trim();
        if (!trimmed || roles.includes(trimmed)) return;
        setRoles([...roles, trimmed]);
        setRoleInput("");
    };

    const removeRole = (role: string) => setRoles(roles.filter((r) => r !== role));

    const handleConfirm = () => {
        onConfirm(roles.length > 0 ? roles : null);
    };

    return (
        <div className={`rpt-dialog-backdrop ${className}`.trim()} role="dialog" aria-modal="true" aria-labelledby="rpt-share-title">
            <div className="rpt-dialog rpt-dialog--md">
                <header className="rpt-dialog__header">
                    <h3 id="rpt-share-title" className="rpt-dialog__title">Share saved report</h3>
                    <button type="button" className="rpt-icon-btn" onClick={onCancel} aria-label="Close dialog" disabled={loading}>
                        <X size={16} />
                    </button>
                </header>
                <div className="rpt-dialog__body">
                    <p className="rpt-dialog__description">
                        Share &ldquo;{report.name}&rdquo; with specific roles. Leave roles empty to share with the whole tenant.
                    </p>
                    <div className="rpt-role-input-row">
                        <input
                            type="text"
                            className="rpt-input"
                            placeholder="Role code (e.g. inventory_controller)"
                            value={roleInput}
                            onChange={(e) => setRoleInput(e.target.value)}
                            aria-label="Role code"
                        />
                        <button type="button" className="rpt-btn rpt-btn--secondary rpt-btn--sm" onClick={addRole} disabled={!roleInput.trim()}>
                            Add role
                        </button>
                    </div>
                    {roles.length > 0 && (
                        <ul className="rpt-role-list">
                            {roles.map((role) => (
                                <li key={role} className="rpt-role-list__item">
                                    <span>{role}</span>
                                    <button type="button" className="rpt-icon-btn" onClick={() => removeRole(role)} aria-label={`Remove ${role}`}>
                                        <X size={14} />
                                    </button>
                                </li>
                            ))}
                        </ul>
                    )}
                </div>
                <footer className="rpt-dialog__footer">
                    <button type="button" className="rpt-btn rpt-btn--secondary" onClick={onCancel} disabled={loading}>
                        Cancel
                    </button>
                    <button type="button" className="rpt-btn rpt-btn--primary" onClick={handleConfirm} disabled={loading}>
                        <Share2 size={14} />
                        <span>{loading ? "Sharing…" : "Share"}</span>
                    </button>
                </footer>
            </div>
        </div>
    );
};

export default SavedReportShareDialog;