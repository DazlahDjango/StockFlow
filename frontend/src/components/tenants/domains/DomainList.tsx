import { useCallback, useEffect, useState } from "react";
import { LuGlobe, LuPlus, LuTrash2, LuShieldCheck } from "react-icons/lu";
import { useDomains, usePermission, useTenant } from "@/hooks/tenants";
import type { TenantDomain } from "@/types/tenants";
import { EmptyState } from "../common/EmptyState";
import { StatusBadge } from "../common/StatusBadge";
import { RequirePermission } from "../common/RequirePermission";
import { ConfirmDialog } from "../common/ConfirmDialog";
import { AddDomainDialog } from "./AddDomainDialog";
import { VerifyDomainDialog } from "./VerifyDomainDialog";

export const DomainList = () => {
    const { data: tenantData } = useTenant();
    const { data, actions, status, isLoading } = useDomains();
    const { can } = usePermission();
    const [addOpen, setAddOpen] = useState(false);
    const [verifyTarget, setVerifyTarget] = useState<TenantDomain | null>(null);
    const [deleteTarget, setDeleteTarget] = useState<TenantDomain | null>(null);
    const [submitting, setSubmitting] = useState(false);
    const slug = tenantData.current?.slug ?? "";

    useEffect(() => {
        if (!slug) return;
        if (status === "idle") actions.list(slug).catch(() => undefined);
    }, [slug, status, actions]);

    const openAdd = useCallback(() => setAddOpen(true), []);
    const closeAdd = useCallback(() => setAddOpen(false), []);
    const openVerify = useCallback((domain: TenantDomain) => setVerifyTarget(domain), []);
    const closeVerify = useCallback(() => setVerifyTarget(null), []);
    const openDelete = useCallback((domain: TenantDomain) => setDeleteTarget(domain), []);
    const closeDelete = useCallback(() => { if (!submitting) setDeleteTarget(null); }, [submitting]);

    const confirmDelete = useCallback(async () => {
        if (!slug || !deleteTarget) return;
        setSubmitting(true);
        try {
            await actions.remove(slug, deleteTarget.id);
            setDeleteTarget(null);
        } finally {
            setSubmitting(false);
        }
    }, [actions, deleteTarget, slug]);

    const canManage = can("domain.manage");

    return (
        <section className="sf-panel">
            <div className="sf-panel__toolbar">
                <div>
                    <h2 className="sf-panel__title">Domains</h2>
                    <p className="sf-panel__meta">Custom domains route to this workspace. Each domain must be verified with a DNS TXT record.</p>
                </div>
                <RequirePermission permission="domain.manage">
                    <button type="button" className="sf-button sf-button--primary" onClick={openAdd} disabled={!canManage}>
                        <LuPlus size={16} aria-hidden="true" />
                        <span>Add domain</span>
                    </button>
                </RequirePermission>
            </div>
            {isLoading && data.items.length === 0 ? <div className="sf-list-skeleton">{[1, 2].map((row) => <div key={row} className="sf-skeleton sf-skeleton--row" />)}</div> : null}
            {!isLoading && data.items.length === 0 ? (
                <EmptyState icon={<LuGlobe size={24} />} title="No domains" description="Add a custom domain to route traffic to this workspace." action={<RequirePermission permission="domain.manage"><button type="button" className="sf-button sf-button--primary" onClick={openAdd}>Add domain</button></RequirePermission>} />
            ) : null}
            {data.items.length > 0 ? (
                <ul className="sf-domain-list" role="list">
                    {data.items.map((domain: TenantDomain) => (
                        <li key={domain.id} className="sf-domain-row">
                            <div className="sf-domain-row__main">
                                <span className="sf-domain-row__hostname">{domain.hostname}</span>
                                <div className="sf-domain-row__badges">
                                    <StatusBadge status={domain.status} />
                                    {domain.is_primary ? <span className="sf-badge sf-badge--violet-soft">Primary</span> : null}
                                </div>
                            </div>
                            <div className="sf-domain-row__side">
                                {domain.status !== "verified" ? (
                                    <RequirePermission permission="domain.manage">
                                        <button type="button" className="sf-button sf-button--secondary sf-button--sm" onClick={() => openVerify(domain)} disabled={!canManage}>
                                            <LuShieldCheck size={16} aria-hidden="true" />
                                            <span>Verify</span>
                                        </button>
                                    </RequirePermission>
                                ) : null}
                                <RequirePermission permission="domain.manage">
                                    <button type="button" className="sf-icon-button sf-icon-button--danger" onClick={() => openDelete(domain)} aria-label={`Remove ${domain.hostname}`} disabled={!canManage}>
                                        <LuTrash2 size={16} />
                                    </button>
                                </RequirePermission>
                            </div>
                        </li>
                    ))}
                </ul>
            ) : null}
            <AddDomainDialog open={addOpen} onClose={closeAdd} />
            <VerifyDomainDialog open={verifyTarget !== null} domain={verifyTarget} onClose={closeVerify} />
            <ConfirmDialog
                open={deleteTarget !== null}
                title={`Remove ${deleteTarget?.hostname ?? "domain"}?`}
                description="Removing a domain stops routing traffic through it. You can add it again later and re-verify."
                confirmLabel="Remove domain"
                variant="danger"
                isSubmitting={submitting}
                onCancel={closeDelete}
                onConfirm={() => { confirmDelete().catch(() => undefined); }}
            />
        </section>
    );
};