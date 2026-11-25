import { useActiveTenant } from "@/contexts/tenants";
import { PageHeader } from "@/components/tenants/common/PageHeader";
import { StatusBadge } from "@/components/tenants/common/StatusBadge";
import { RequirePermission } from "@/components/tenants/common/RequirePermission";
import { TenantGeneralForm } from "@/components/tenants/tenant/TenantGeneralForm";
import { TenantLifecycleActions } from "@/components/tenants/tenant/TenantLifecycleActions";

export const TenantOverviewPage = () => {
    const { tenant, membership, role, isOwner, isAdmin } = useActiveTenant();
    return (
        <>
            <PageHeader title={tenant?.name ?? "Workspace"} description={tenant?.slug ? `Workspace slug: ${tenant.slug}` : undefined} actions={<TenantLifecycleActions />} />
            <section className="sf-panel">
                <div className="sf-panel__toolbar">
                    <div>
                        <h2 className="sf-panel__title">Workspace details</h2>
                        <p className="sf-panel__meta">Name, contact details, and locale for this workspace.</p>
                    </div>
                    <div className="sf-action-row">
                        {tenant ? <StatusBadge status={tenant.status} /> : null}
                        {role ? <span className="sf-badge sf-badge--violet-soft">{role.replace(/_/g, " ")}</span> : null}
                    </div>
                </div>
                <RequirePermission permission="tenant.manage" fallback={<p className="sf-panel__meta">You do not have permission to edit workspace details.</p>}>
                    <TenantGeneralForm />
                </RequirePermission>
            </section>
            <section className="sf-panel">
                <h2 className="sf-panel__title">Your access</h2>
                <dl className="sf-detail-list">
                    <div className="sf-detail-list__row">
                        <dt className="sf-detail-list__label">Membership</dt>
                        <dd className="sf-detail-list__value">{membership ? membership.status : "—"}</dd>
                    </div>
                    <div className="sf-detail-list__row">
                        <dt className="sf-detail-list__label">Role</dt>
                        <dd className="sf-detail-list__value">{role ?? "—"}</dd>
                    </div>
                    <div className="sf-detail-list__row">
                        <dt className="sf-detail-list__label">Access</dt>
                        <dd className="sf-detail-list__value">{isOwner ? "Owner" : isAdmin ? "Admin" : "Member"}</dd>
                    </div>
                </dl>
            </section>
        </>
    );
};