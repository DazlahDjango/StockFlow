import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { LuCheck, LuChevronsUpDown, LuPlus } from "react-icons/lu";
import { useTenant, useTenantContext, useTenantSlug } from "@/hooks/tenants";
import { StatusBadge } from "../common/StatusBadge";
import type { Tenant } from "@/types/tenants";

export const TenantSwitcher = () => {
    const navigate = useNavigate();
    const slug = useTenantSlug();
    const { data } = useTenantContext();
    const { data: tenantData, status, actions } = useTenant();
    const [open, setOpen] = useState(false);
    const items = tenantData.items;
    const isLoading = status === "loading";

    const load = useCallback(() => {
        if (items.length === 0 && status === "idle") actions.list().catch(() => undefined);
    }, [items.length, status, actions]);

    useEffect(() => {
        load();
    }, [load]);

    const label = useMemo(() => {
        if (data.tenant?.name) return data.tenant.name;
        const current = items.find((entry: Tenant) => entry.slug === slug);
        return current?.name ?? "Select workspace";
    }, [data.tenant?.name, items, slug]);

    const onSelect = useCallback((nextSlug: string) => {
        setOpen(false);
        if (nextSlug === slug) return;
        navigate(`/t/${nextSlug}/dashboard`);
    }, [navigate, slug]);

    const toggle = useCallback(() => setOpen((value) => !value), []);

    return (
        <div className="sf-switcher">
            <button type="button" className="sf-switcher__trigger" onClick={toggle} aria-haspopup="listbox" aria-expanded={open} aria-label="Switch workspace">
                <span className="sf-switcher__label">{label}</span>
                <LuChevronsUpDown size={16} aria-hidden="true" />
            </button>
            {open ? (
                <ul className="sf-switcher__menu" role="listbox" aria-label="Workspaces">
                    {isLoading ? <li className="sf-switcher__empty">Loading workspaces...</li> : null}
                    {!isLoading && items.length === 0 ? <li className="sf-switcher__empty">No workspaces found</li> : null}
                    {items.map((tenant: Tenant) => (
                        <li key={tenant.id} role="option" aria-selected={tenant.slug === slug}>
                            <button type="button" className="sf-switcher__item" onClick={() => onSelect(tenant.slug)}>
                                <span className="sf-switcher__item-text">
                                    <span className="sf-switcher__item-name">{tenant.name}</span>
                                    <span className="sf-switcher__item-slug">{tenant.slug}</span>
                                </span>
                                <span className="sf-switcher__item-meta">
                                    <StatusBadge status={tenant.status} />
                                    {tenant.slug === slug ? <LuCheck size={16} aria-label="Current workspace" /> : null}
                                </span>
                            </button>
                        </li>
                    ))}
                    <li className="sf-switcher__footer">
                        <button type="button" className="sf-switcher__create" onClick={() => { setOpen(false); navigate("/tenants/new"); }}>
                            <LuPlus size={16} aria-hidden="true" />
                            <span>Create workspace</span>
                        </button>
                    </li>
                </ul>
            ) : null}
        </div>
    );
};