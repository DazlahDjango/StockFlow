import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { LuX } from "react-icons/lu";
import { useMemberships, usePermission, useTenant } from "@/hooks/tenants";
import type { ChangeMemberRoleDto, TenantMembership, TenantRole } from "@/types/tenants";
import { RoleBadge } from "../common/RoleBadge";

type ChangeRoleDialogProps = {
    open: boolean;
    member: TenantMembership;
    onClose: () => void;
};

const ASSIGNABLE_ROLES: TenantRole[] = ["admin", "operations_manager", "inventory_controller", "warehouse_manager", "warehouse_staff", "procurement_officer", "sales_representative", "finance", "auditor"];

export const ChangeRoleDialog = ({ open, member, onClose }: ChangeRoleDialogProps) => {
    const { data: tenantData } = useTenant();
    const { actions } = useMemberships();
    const { can } = usePermission();
    const [role, setRole] = useState<TenantRole>(member.role);
    const [error, setError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);
    const slug = tenantData.current?.slug ?? "";
    const canChange = can("member.change_role") && member.role !== "owner";

    useEffect(() => {
        if (!open) return;
        setRole(member.role);
        setError(null);
        setSubmitting(false);
    }, [open, member.role]);

    const onChange = useCallback((event: React.ChangeEvent<HTMLSelectElement>) => setRole(event.target.value as TenantRole), []);

    const submit = useCallback(async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        if (!slug) return;
        if (role === member.role) { onClose(); return; }
        setSubmitting(true);
        setError(null);
        try {
            const payload: ChangeMemberRoleDto = { role };
            await actions.changeRole(slug, member.id, payload);
            onClose();
        } catch {
            setError("Could not change role. Try again.");
        } finally {
            setSubmitting(false);
        }
    }, [actions, member.id, member.role, onClose, role, slug]);

    const close = useCallback(() => { if (!submitting) onClose(); }, [submitting, onClose]);

    if (!open) return null;

    return (
        <div className="sf-dialog__backdrop" role="presentation" onClick={(event) => { if (event.target === event.currentTarget) close(); }}>
            <form className="sf-dialog" role="dialog" aria-modal="true" aria-labelledby="sf-role-title" onSubmit={submit} noValidate>
                <div className="sf-dialog__header">
                    <h2 id="sf-role-title" className="sf-dialog__title">Change role</h2>
                    <button type="button" className="sf-icon-button" onClick={close} aria-label="Close dialog" disabled={submitting}>
                        <LuX size={18} />
                    </button>
                </div>
                <div className="sf-dialog__body">
                    <p className="sf-dialog__hint">Updating {member.user_full_name}&apos;s role changes their permissions in this workspace.</p>
                    <div className="sf-dialog__meta">
                        <span>Current role</span>
                        <RoleBadge role={member.role} />
                    </div>
                    <label className="sf-field">
                        <span className="sf-field__label">New role</span>
                        <select className="sf-input" value={role} onChange={onChange} disabled={submitting || !canChange}>
                            {ASSIGNABLE_ROLES.map((assignable) => <option key={assignable} value={assignable}>{assignable.replace(/_/g, " ")}</option>)}
                        </select>
                    </label>
                    {!canChange && member.role === "owner" ? <p className="sf-field__error">Use Transfer ownership to change the owner role.</p> : null}
                    {!canChange && member.role !== "owner" ? <p className="sf-field__error">You do not have permission to change roles.</p> : null}
                    {error ? <p className="sf-field__error">{error}</p> : null}
                </div>
                <div className="sf-dialog__footer">
                    <button type="button" className="sf-button sf-button--secondary" onClick={close} disabled={submitting}>Cancel</button>
                    <button type="submit" className="sf-button sf-button--primary" disabled={submitting || !canChange}>{submitting ? "Saving..." : "Save role"}</button>
                </div>
            </form>
        </div>
    );
};