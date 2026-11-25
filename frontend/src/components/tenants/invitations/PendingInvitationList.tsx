import { useCallback, useEffect, useMemo, useState } from "react";
import { LuMail, LuSearch } from "react-icons/lu";
import { useInvitations, usePermission, useTenant } from "@/hooks/tenants";
import type { InvitationStatus, TenantInvitation } from "@/types/tenants";
import { EmptyState } from "../common/EmptyState";
import { RoleBadge } from "../common/RoleBadge";
import { StatusBadge } from "../common/StatusBadge";
import { RequirePermission } from "../common/RequirePermission";
import { RevokeInvitationDialog } from "./RevokeInvitationDialog";

const STATUS_FILTERS: Array<{ value: InvitationStatus | "all"; label: string }> = [
    { value: "all", label: "All" },
    { value: "pending", label: "Pending" },
    { value: "accepted", label: "Accepted" },
    { value: "declined", label: "Declined" },
    { value: "revoked", label: "Revoked" },
    { value: "expired", label: "Expired" },
];

export const PendingInvitationList = () => {
    const { data: tenantData } = useTenant();
    const { data, actions, status, isLoading } = useInvitations();
    const { can } = usePermission();
    const [query, setQuery] = useState("");
    const [statusFilter, setStatusFilter] = useState<InvitationStatus | "all">("pending");
    const [revokeTarget, setRevokeTarget] = useState<TenantInvitation | null>(null);
    const slug = tenantData.current?.slug ?? "";

    useEffect(() => {
        if (!slug) return;
        if (status === "idle") actions.list(slug).catch(() => undefined);
    }, [slug, status, actions]);

    const filtered = useMemo(() => {
        const needle = query.trim().toLowerCase();
        return data.items.filter((invitation: TenantInvitation) => {
            const matchesStatus = statusFilter === "all" ? true : invitation.status === statusFilter;
            const matchesQuery = needle.length === 0 ? true : invitation.email.toLowerCase().includes(needle);
            return matchesStatus && matchesQuery;
        });
    }, [data.items, query, statusFilter]);

    const onChangeQuery = useCallback((event: React.ChangeEvent<HTMLInputElement>) => setQuery(event.target.value), []);
    const onFilter = useCallback((value: InvitationStatus | "all") => setStatusFilter(value), []);
    const openRevoke = useCallback((invitation: TenantInvitation) => setRevokeTarget(invitation), []);
    const closeRevoke = useCallback(() => setRevokeTarget(null), []);

    const count = filtered.length;
    const canRevoke = can("invitation.revoke");

    return (
        <section className="sf-panel">
            <div className="sf-panel__toolbar">
                <div className="sf-search">
                    <LuSearch size={16} aria-hidden="true" />
                    <input className="sf-search__input" value={query} onChange={onChangeQuery} placeholder="Search invitations" aria-label="Search invitations" />
                </div>
                <div className="sf-filter-group" role="group" aria-label="Filter by status">
                    {STATUS_FILTERS.map((filter) => (
                        <button key={filter.value} type="button" className={`sf-chip ${statusFilter === filter.value ? "sf-chip--active" : ""}`} onClick={() => onFilter(filter.value)} aria-pressed={statusFilter === filter.value}>
                            {filter.label}
                        </button>
                    ))}
                </div>
            </div>
            <p className="sf-panel__meta">{count} {count === 1 ? "invitation" : "invitations"}</p>
            {isLoading && data.items.length === 0 ? <div className="sf-list-skeleton">{[1, 2, 3].map((row) => <div key={row} className="sf-skeleton sf-skeleton--row" />)}</div> : null}
            {!isLoading && count === 0 ? (
                <EmptyState title="No invitations found" description={query || statusFilter !== "all" ? "Try a different search or filter." : "Invite a teammate to get started."} />
            ) : null}
            {count > 0 ? (
                <ul className="sf-invitation-list" role="list">
                    {filtered.map((invitation: TenantInvitation) => (
                        <li key={invitation.id} className="sf-invitation-row">
                            <div className="sf-invitation-row__main">
                                <span className="sf-avatar" aria-hidden="true"><LuMail size={16} /></span>
                                <div className="sf-invitation-row__text">
                                    <span className="sf-invitation-row__email">{invitation.email}</span>
                                    <span className="sf-invitation-row__meta">
                                        <span>Invited {invitation.invited_by_email ?? "—"}</span>
                                        <span>Expires {new Date(invitation.expires_at).toLocaleDateString()}</span>
                                    </span>
                                </div>
                            </div>
                            <div className="sf-invitation-row__side">
                                <RoleBadge role={invitation.role} />
                                <StatusBadge status={invitation.status} />
                                {invitation.status === "pending" ? (
                                    <RequirePermission permission="invitation.revoke">
                                        <button type="button" className="sf-button sf-button--danger sf-button--sm" onClick={() => openRevoke(invitation)} disabled={!canRevoke}>
                                            Revoke
                                        </button>
                                    </RequirePermission>
                                ) : null}
                            </div>
                        </li>
                    ))}
                </ul>
            ) : null}
            <RevokeInvitationDialog open={revokeTarget !== null} invitation={revokeTarget} onClose={closeRevoke} />
        </section>
    );
};