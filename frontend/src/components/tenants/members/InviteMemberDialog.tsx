import { useCallback, useEffect, useMemo, useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { LuCheck, LuMail, LuX } from "react-icons/lu";
import { useMemberships, usePermission, useTenant } from "@/hooks/tenants";
import type { InviteMemberDto, TenantInvitation, TenantRole } from "@/types/tenants";
import { RoleBadge } from "../common/RoleBadge";

type InviteMemberDialogProps = {
    open: boolean;
    onClose: () => void;
};

const ASSIGNABLE_ROLES: TenantRole[] = ["admin", "operations_manager", "inventory_controller", "warehouse_manager", "warehouse_staff", "procurement_officer", "sales_representative", "finance", "auditor"];

export const InviteMemberDialog = ({ open, onClose }: InviteMemberDialogProps) => {
    const { data: tenantData } = useTenant();
    const { actions } = useMemberships();
    const { can } = usePermission();
    const [email, setEmail] = useState("");
    const [role, setRole] = useState<TenantRole>("warehouse_staff");
    const [error, setError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);
    const [invitation, setInvitation] = useState<TenantInvitation | null>(null);
    const slug = tenantData.current?.slug ?? "";
    const canInvite = can("member.invite");

    useEffect(() => {
        if (!open) return;
        setEmail("");
        setRole("warehouse_staff");
        setError(null);
        setInvitation(null);
        setSubmitting(false);
    }, [open]);

    const onChangeEmail = useCallback((event: ChangeEvent<HTMLInputElement>) => { setEmail(event.target.value); setError(null); }, []);
    const onChangeRole = useCallback((event: ChangeEvent<HTMLSelectElement>) => setRole(event.target.value as TenantRole), []);

    const submit = useCallback(async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        if (!slug) return;
        const trimmed = email.trim().toLowerCase();
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmed)) { setError("Enter a valid email address"); return; }
        setSubmitting(true);
        setError(null);
        try {
            const payload: InviteMemberDto = { email: trimmed, role };
            const result = await actions.invite(slug, payload);
            setInvitation(result);
        } catch {
            setError("Could not send invitation. Try again.");
        } finally {
            setSubmitting(false);
        }
    }, [actions, email, role, slug]);

    const close = useCallback(() => { if (submitting) return; onClose(); }, [submitting, onClose]);
    const copyToken = useCallback(() => { if (invitation?.token) navigator.clipboard.writeText(invitation.token).catch(() => undefined); }, [invitation?.token]);

    const token = invitation?.token ?? null;
    const canSubmit = useMemo(() => canInvite && email.trim().length > 0 && !submitting, [canInvite, email, submitting]);

    if (!open) return null;

    return (
        <div className="sf-dialog__backdrop" role="presentation" onClick={(event) => { if (event.target === event.currentTarget) close(); }}>
            <div className="sf-dialog" role="dialog" aria-modal="true" aria-labelledby="sf-invite-title">
                <div className="sf-dialog__header">
                    <h2 id="sf-invite-title" className="sf-dialog__title">Invite member</h2>
                    <button type="button" className="sf-icon-button" onClick={close} aria-label="Close dialog" disabled={submitting}>
                        <LuX size={18} />
                    </button>
                </div>
                {token === null ? (
                    <form className="sf-dialog__body" onSubmit={submit} noValidate>
                        <p className="sf-dialog__hint">An invitation will be created for this email with the selected role.</p>
                        <label className="sf-field">
                            <span className="sf-field__label">Email</span>
                            <input className="sf-input" type="email" value={email} onChange={onChangeEmail} disabled={submitting} placeholder="name@company.com" />
                        </label>
                        <label className="sf-field">
                            <span className="sf-field__label">Role</span>
                            <select className="sf-input" value={role} onChange={onChangeRole} disabled={submitting}>
                                {ASSIGNABLE_ROLES.map((assignable) => <option key={assignable} value={assignable}>{assignable.replace(/_/g, " ")}</option>)}
                            </select>
                        </label>
                        {error ? <p className="sf-field__error">{error}</p> : null}
                        <div className="sf-dialog__footer">
                            <button type="button" className="sf-button sf-button--secondary" onClick={close} disabled={submitting}>Cancel</button>
                            <button type="submit" className="sf-button sf-button--primary" disabled={!canSubmit}>{submitting ? "Sending..." : "Send invitation"}</button>
                        </div>
                    </form>
                ) : (
                    <div className="sf-dialog__body">
                        <p className="sf-dialog__hint"><LuMail size={16} aria-hidden="true" /> Invitation created for {invitation?.email}.</p>
                        <p className="sf-dialog__hint">Share this one-time token with the invitee. It will not be shown again.</p>
                        <div className="sf-token">
                            <code className="sf-token__value">{token}</code>
                            <button type="button" className="sf-button sf-button--secondary" onClick={copyToken}>Copy</button>
                        </div>
                        <div className="sf-dialog__footer">
                            <span className="sf-form__saved"><LuCheck size={16} aria-hidden="true" /> Invitation sent</span>
                            <button type="button" className="sf-button sf-button--primary" onClick={close}>Done</button>
                        </div>
                    </div>
                )}
                <div className="sf-dialog__meta">
                    <span>Assigned role</span>
                    <RoleBadge role={invitation?.role ?? role} />
                </div>
            </div>
        </div>
    );
};