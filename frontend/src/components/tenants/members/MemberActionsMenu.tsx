import { useCallback, useEffect, useRef, useState } from "react";
import { LuBan, LuCirclePlay, LuEllipsis, LuPencil, LuTrash2 } from "react-icons/lu";
import { useMemberships, usePermission, useTenant } from "@/hooks/tenants";
import type { TenantMembership } from "@/types/tenants";
import { ConfirmDialog } from "../common/ConfirmDialog";
import { ChangeRoleDialog } from "./ChangeRoleDialog";

type MemberActionsMenuProps = {
    member: TenantMembership;
};

type PendingAction = "suspend" | "reactivate" | "remove" | null;

export const MemberActionsMenu = ({ member }: MemberActionsMenuProps) => {
    const { data: tenantData } = useTenant();
    const { actions } = useMemberships();
    const { can } = usePermission();
    const [open, setOpen] = useState(false);
    const [roleOpen, setRoleOpen] = useState(false);
    const [pending, setPending] = useState<PendingAction>(null);
    const [submitting, setSubmitting] = useState(false);
    const containerRef = useRef<HTMLDivElement | null>(null);
    const slug = tenantData.current?.slug ?? "";
    const isOwner = member.role === "owner";
    const canChangeRole = can("member.change_role") && !isOwner;
    const canSuspend = can("member.suspend") && !isOwner;
    const canReactivate = can("member.reactivate") && member.status === "suspended";
    const canRemove = can("member.remove") && !isOwner;

    useEffect(() => {
        if (!open) return;
        const onDocClick = (event: MouseEvent) => {
            if (containerRef.current && !containerRef.current.contains(event.target as Node)) setOpen(false);
        };
        document.addEventListener("mousedown", onDocClick);
        return () => document.removeEventListener("mousedown", onDocClick);
    }, [open]);

    const toggle = useCallback(() => setOpen((value) => !value), []);
    const close = useCallback(() => setOpen(false), []);

    const onSuspend = useCallback(() => { setOpen(false); setPending("suspend"); }, []);
    const onReactivate = useCallback(() => { setOpen(false); setPending("reactivate"); }, []);
    const onRemove = useCallback(() => { setOpen(false); setPending("remove"); }, []);
    const onChangeRole = useCallback(() => { setOpen(false); setRoleOpen(true); }, []);

    const closeConfirm = useCallback(() => { if (!submitting) setPending(null); }, [submitting]);

    const run = useCallback(async (action: Exclude<PendingAction, null>) => {
        if (!slug) return;
        setSubmitting(true);
        try {
            if (action === "suspend") await actions.suspend(slug, member.id);
            if (action === "reactivate") await actions.reactivate(slug, member.id);
            if (action === "remove") await actions.remove(slug, member.id);
            setPending(null);
        } finally {
            setSubmitting(false);
        }
    }, [actions, member.id, slug]);

    const confirmConfig = (() => {
        if (pending === "suspend") return { title: `Suspend ${member.user_full_name}?`, description: "This member will lose access until reactivated.", confirmLabel: "Suspend" };
        if (pending === "reactivate") return { title: `Reactivate ${member.user_full_name}?`, description: "This member will regain access to the workspace.", confirmLabel: "Reactivate" };
        if (pending === "remove") return { title: `Remove ${member.user_full_name}?`, description: "Removing a member revokes their access. This cannot be undone from the UI.", confirmLabel: "Remove" };
        return null;
    })();

    const variant = pending === "reactivate" ? "primary" as const : "danger" as const;

    return (
        <div className="sf-menu" ref={containerRef}>
            <button type="button" className="sf-icon-button" onClick={toggle} aria-haspopup="menu" aria-expanded={open} aria-label={`Actions for ${member.user_full_name}`}>
                <LuEllipsis size={18} />
            </button>
            {open ? (
                <ul className="sf-menu__list" role="menu">
                    <li role="none">
                        <button type="button" role="menuitem" className="sf-menu__item" onClick={onChangeRole} disabled={!canChangeRole}>
                            <LuPencil size={16} aria-hidden="true" />
                            <span>Change role</span>
                        </button>
                    </li>
                    {member.status === "active" ? (
                        <li role="none">
                            <button type="button" role="menuitem" className="sf-menu__item" onClick={onSuspend} disabled={!canSuspend}>
                                <LuBan size={16} aria-hidden="true" />
                                <span>Suspend</span>
                            </button>
                        </li>
                    ) : null}
                    {member.status === "suspended" ? (
                        <li role="none">
                            <button type="button" role="menuitem" className="sf-menu__item" onClick={onReactivate} disabled={!canReactivate}>
                                <LuCirclePlay size={16} aria-hidden="true" />
                                <span>Reactivate</span>
                            </button>
                        </li>
                    ) : null}
                    <li role="none">
                        <button type="button" role="menuitem" className="sf-menu__item sf-menu__item--danger" onClick={onRemove} disabled={!canRemove}>
                            <LuTrash2 size={16} aria-hidden="true" />
                            <span>Remove</span>
                        </button>
                    </li>
                </ul>
            ) : null}
            {confirmConfig ? (
                <ConfirmDialog
                    open={pending !== null}
                    title={confirmConfig.title}
                    description={confirmConfig.description}
                    confirmLabel={confirmConfig.confirmLabel}
                    variant={variant}
                    isSubmitting={submitting}
                    onCancel={closeConfirm}
                    onConfirm={() => { if (pending) run(pending).catch(() => undefined); }}
                />
            ) : null}
            <ChangeRoleDialog open={roleOpen} member={member} onClose={() => setRoleOpen(false)} />
        </div>
    );
};