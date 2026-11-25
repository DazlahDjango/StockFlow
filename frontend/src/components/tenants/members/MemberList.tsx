import { useCallback, useEffect, useMemo, useState } from "react";
import { LuSearch, LuUserPlus } from "react-icons/lu";
import { useMemberships, usePermission, useTenant } from "@/hooks/tenants";
import type { MembershipStatus, TenantMembership } from "@/types/tenants";
import { EmptyState } from "../common/EmptyState";
import { RequirePermission } from "../common/RequirePermission";
import { MemberRow } from "./MemberRow";

type MemberListProps = {
    onInvite?: () => void;
};

const STATUS_FILTERS: Array<{ value: MembershipStatus | "all"; label: string }> = [
    { value: "all", label: "All" },
    { value: "active", label: "Active" },
    { value: "invited", label: "Invited" },
    { value: "suspended", label: "Suspended" },
];

export const MemberList = ({ onInvite }: MemberListProps) => {
    const { data: tenantData } = useTenant();
    const { data, actions, status, isLoading } = useMemberships();
    const { can } = usePermission();
    const [query, setQuery] = useState("");
    const [statusFilter, setStatusFilter] = useState<MembershipStatus | "all">("all");
    const slug = tenantData.current?.slug ?? "";

    useEffect(() => {
        if (!slug) return;
        if (status === "idle") actions.list(slug).catch(() => undefined);
    }, [slug, status, actions]);

    const filtered = useMemo(() => {
        const needle = query.trim().toLowerCase();
        return data.items.filter((member: TenantMembership) => {
            const matchesStatus = statusFilter === "all" ? true : member.status === statusFilter;
            const matchesQuery = needle.length === 0 ? true : member.user_full_name.toLowerCase().includes(needle) || member.user_email.toLowerCase().includes(needle);
            return matchesStatus && matchesQuery;
        });
    }, [data.items, query, statusFilter]);

    const onChangeQuery = useCallback((event: React.ChangeEvent<HTMLInputElement>) => setQuery(event.target.value), []);
    const onFilter = useCallback((value: MembershipStatus | "all") => setStatusFilter(value), []);

    const count = filtered.length;

    return (
        <section className="sf-panel">
            <div className="sf-panel__toolbar">
                <div className="sf-search">
                    <LuSearch size={16} aria-hidden="true" />
                    <input className="sf-search__input" value={query} onChange={onChangeQuery} placeholder="Search members" aria-label="Search members" />
                </div>
                <div className="sf-filter-group" role="group" aria-label="Filter by status">
                    {STATUS_FILTERS.map((filter) => (
                        <button key={filter.value} type="button" className={`sf-chip ${statusFilter === filter.value ? "sf-chip--active" : ""}`} onClick={() => onFilter(filter.value)} aria-pressed={statusFilter === filter.value}>
                            {filter.label}
                        </button>
                    ))}
                </div>
                <RequirePermission permission="member.invite">
                    <button type="button" className="sf-button sf-button--primary" onClick={onInvite} disabled={!can("member.invite")}>
                        <LuUserPlus size={16} aria-hidden="true" />
                        <span>Invite member</span>
                    </button>
                </RequirePermission>
            </div>
            <p className="sf-panel__meta">{count} {count === 1 ? "member" : "members"}</p>
            {isLoading && data.items.length === 0 ? <div className="sf-list-skeleton">{[1, 2, 3].map((row) => <div key={row} className="sf-skeleton sf-skeleton--row" />)}</div> : null}
            {!isLoading && count === 0 ? (
                <EmptyState title="No members found" description={query || statusFilter !== "all" ? "Try a different search or filter." : "Invite your first teammate to get started."} action={<RequirePermission permission="member.invite"><button type="button" className="sf-button sf-button--primary" onClick={onInvite}>Invite member</button></RequirePermission>} />
            ) : null}
            {count > 0 ? (
                <ul className="sf-member-list" role="list">
                    {filtered.map((member: TenantMembership) => <MemberRow key={member.id} member={member} />)}
                </ul>
            ) : null}
        </section>
    );
};