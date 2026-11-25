import { useCallback, useMemo, useState } from "react";
import { LuArchive, LuCirclePlay, LuCircleStop } from "react-icons/lu";
import { usePermission, useTenant } from "@/hooks/tenants";
import { ConfirmDialog } from "../common/ConfirmDialog";
import { RequirePermission } from "../common/RequirePermission";

type PendingAction = "activate" | "suspend" | "archive" | null;

export const TenantLifecycleActions = () => {
    const { data, actions, isLoading } = useTenant();
    const { can } = usePermission();
    const [pending, setPending] = useState<PendingAction>(null);
    const [submitting, setSubmitting] = useState(false);
    const current = data.current;
    const slug = current?.slug ?? "";

    const canManage = can("tenant.manage");
    const canArchive = can("tenant.manage");

    const close = useCallback(() => { if (!submitting) setPending(null); }, [submitting]);

    const run = useCallback(async (action: Exclude<PendingAction, null>) => {
        if (!slug) return;
        setSubmitting(true);
        try {
            if (action === "activate") await actions.activate(slug);
            if (action === "suspend") await actions.suspend(slug);
            if (action === "archive") await actions.archive(slug);
            setPending(null);
        } finally {
            setSubmitting(false);
        }
    }, [actions, slug]);

    const config = useMemo(() => {
        if (pending === "activate") return { title: `Activate ${current?.name ?? "workspace"}?`, description: "Members regain access to this workspace immediately.", confirmLabel: "Activate", variant: "primary" as const };
        if (pending === "suspend") return { title: `Suspend ${current?.name ?? "workspace"}?`, description: "Members will lose access until the workspace is reactivated. Existing data is retained.", confirmLabel: "Suspend", variant: "danger" as const };
        if (pending === "archive") return { title: `Archive ${current?.name ?? "workspace"}?`, description: "Archiving is high-impact. Confirm that this workspace should be archived before proceeding.", confirmLabel: "Archive", variant: "danger" as const };
        return null;
    }, [pending, current?.name]);

    if (!current) return null;

    return (
        <RequirePermission permission="tenant.manage">
            <div className="sf-action-row">
                {current.status === "suspended" ? (
                    <button type="button" className="sf-button sf-button--success" onClick={() => setPending("activate")} disabled={!canManage || isLoading}>
                        <LuCirclePlay size={16} aria-hidden="true" />
                        <span>Activate</span>
                    </button>
                ) : null}
                {current.status === "active" ? (
                    <button type="button" className="sf-button sf-button--warning" onClick={() => setPending("suspend")} disabled={!canManage || isLoading}>
                        <LuCircleStop size={16} aria-hidden="true" />
                        <span>Suspend</span>
                    </button>
                ) : null}
                {current.status !== "archived" ? (
                    <button type="button" className="sf-button sf-button--danger" onClick={() => setPending("archive")} disabled={!canArchive || isLoading}>
                        <LuArchive size={16} aria-hidden="true" />
                        <span>Archive</span>
                    </button>
                ) : null}
            </div>
            {config ? (
                <ConfirmDialog
                    open={pending !== null}
                    title={config.title}
                    description={config.description}
                    confirmLabel={config.confirmLabel}
                    variant={config.variant}
                    isSubmitting={submitting}
                    onCancel={close}
                    onConfirm={() => { if (pending) run(pending).catch(() => undefined); }}
                />
            ) : null}
        </RequirePermission>
    );
};