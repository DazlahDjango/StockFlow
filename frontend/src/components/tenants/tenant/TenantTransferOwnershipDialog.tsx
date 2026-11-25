import { useCallback, useEffect, useMemo, useState } from "react";
import { LuX } from "react-icons/lu";
import { useMemberships, usePermission, useTenant } from "@/hooks/tenants";
import { RoleBadge } from "../common/RoleBadge";
import type { TenantMembership } from "@/types/tenants";

type TenantTransferOwnershipDialogProps = {
    open: boolean;
    onClose: () => void;
};

export const TenantTransferOwnershipDialog = ({ open, onClose }: TenantTransferOwnershipDialogProps) => {
    const { data: tenantData, actions: tenantActions } = useTenant();
    const { data: membershipData, actions: membershipActions } = useMemberships();
    const { can } = usePermission();
    const [selectedId, setSelectedId] = useState<number | null>(null);
    const [submitting, setSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const slug = tenantData.current?.slug ?? "";
    const canTransfer = can("tenant.transfer_ownership");
    const candidates = useMemo(() => membershipData.items.filter((entry: TenantMembership) => entry.status === "active" && entry.role !== "owner"), [membershipData.items]);

    useEffect(() => {
        if (!open || !slug) return;
        if (membershipData.items.length === 0) membershipActions.list(slug).catch(() => undefined);
    }, [open, slug, membershipData.items.length, membershipActions]);

    const close = useCallback(() => {
        if (submitting) return;
        setSelectedId(null);
        setError(null);
        onClose();
    }, [submitting, onClose]);

    const submit = useCallback(async () => {
        if (!slug || selectedId === null) return;
        setSubmitting(true);
        setError(null);
        try {
            await tenantActions.transferOwnership(slug, { membership_id: selectedId });
            setSelectedId(null);
            onClose();
        } catch {
            setError("Could not transfer ownership. Try again.");
        } finally {
            setSubmitting(false);
        }
    }, [slug, selectedId, tenantActions, onClose]);

    if (!open) return null;

    return (
        <div className="sf-dialog__backdrop" role="presentation" onClick={(event) => { if (event.target === event.currentTarget) close(); }}>
            <div className="sf-dialog" role="dialog" aria-modal="true" aria-labelledby="sf-transfer-title">
                <div className="sf-dialog__header">
                    <h2 id="sf-transfer-title" className="sf-dialog__title">Transfer ownership</h2>
                    <button type="button" className="sf-icon-button" onClick={close} aria-label="Close dialog" disabled={submitting}>
                        <LuX size={18} />
                    </button>
                </div>
                <div className="sf-dialog__body">
                    <p className="sf-dialog__hint">The selected member becomes the workspace owner. This is a high-impact action.</p>
                    {!canTransfer ? <p className="sf-field__error">You do not have permission to transfer ownership.</p> : null}
                    {candidates.length === 0 ? <p className="sf-dialog__hint">No eligible members to transfer ownership to.</p> : null}
                    <ul className="sf-transfer-list" role="radiogroup" aria-label="New owner">
                        {candidates.map((member: TenantMembership) => (
                            <li key={member.id}>
                                <label className="sf-transfer-list__item">
                                    <input type="radio" name="new-owner" value={member.id} checked={selectedId === member.id} onChange={() => setSelectedId(member.id)} disabled={submitting || !canTransfer} />
                                    <span className="sf-transfer-list__text">
                                        <span className="sf-transfer-list__name">{member.user_full_name}</span>
                                        <span className="sf-transfer-list__email">{member.user_email}</span>
                                    </span>
                                    <RoleBadge role={member.role} />
                                </label>
                            </li>
                        ))}
                    </ul>
                    {error ? <p className="sf-field__error">{error}</p> : null}
                </div>
                <div className="sf-dialog__footer">
                    <button type="button" className="sf-button sf-button--secondary" onClick={close} disabled={submitting}>Cancel</button>
                    <button type="button" className="sf-button sf-button--danger" onClick={() => submit().catch(() => undefined)} disabled={submitting || !canTransfer || selectedId === null}>{submitting ? "Transferring..." : "Transfer ownership"}</button>
                </div>
            </div>
        </div>
    );
};