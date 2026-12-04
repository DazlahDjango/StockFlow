import React from "react";
import { Link, useParams } from "react-router-dom";
import {
    LuBoxes,
    LuLayoutDashboard,
    LuPackage,
    LuUsers,
    LuShield,
    LuSettings,
    LuTruck,
    LuWarehouse,
    LuUserPlus
} from "react-icons/lu";
import { useActiveTenant } from "@/providers/tenant/TenantProvider";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";
import { accountsPaths } from "@/constants/routes/accounts";
import { warehousePaths } from "@/constants/routes/warehouse";
import { tenantPaths } from "@/constants/routes/tenants";
import SidebarItem from "./SidebarItem";
import SidebarGroup from "./SidebarGroup";

interface SidebarProps {
    isOpen: boolean;
    onClose: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isOpen, onClose }) => {
    const { slug } = useParams<{ slug: string }>();
    const tenantSlug = slug || "";

    const { isOwner, isAdmin } = useActiveTenant();
    const { user } = useCurrentUser();

    if (!user || !tenantSlug) return null;

    // A user is an admin if they are a tenant owner, tenant admin, or platform staff
    const isPlatformStaff = user.is_staff;

    return (
        <>
            {isOpen && <div className="sf-sidebar-overlay" onClick={onClose} />}

            <aside className={`sf-sidebar ${isOpen ? "sf-sidebar-open" : ""}`}>
                <Link to={tenantPaths.dashboard(tenantSlug)} className="sf-sidebar-brand">
                    <LuBoxes size={28} className="sf-text-primary" />
                    <span>StockFlow</span>
                </Link>

                <nav className="sf-sidebar-nav">
                    <SidebarGroup label="Overview">
                        <SidebarItem
                            label="Dashboard"
                            to={tenantPaths.dashboard(tenantSlug)}
                            icon={LuLayoutDashboard}
                            end
                        />
                    </SidebarGroup>

                    <SidebarGroup label="Inventory">
                        <SidebarItem label="Products" to={`/t/${tenantSlug}/catalog`} icon={LuPackage} />
                        <SidebarItem label="Warehouses" to={warehousePaths.warehouses(tenantSlug)} icon={LuWarehouse} />
                        <SidebarItem label="Suppliers" to={`/t/${tenantSlug}/suppliers`} icon={LuTruck} />
                    </SidebarGroup>

                    {/* Admin section visible to Tenant Owners, Admins, or Platform Staff */}
                    {(isOwner || isAdmin || isPlatformStaff) && (
                        <SidebarGroup label="Administration">
                            <SidebarItem
                                label="Users"
                                to={accountsPaths.users(tenantSlug)}
                                icon={LuUsers}
                            />
                            <SidebarItem
                                label="Roles"
                                to={accountsPaths.roles(tenantSlug)}
                                icon={LuShield}
                            />
                            <SidebarItem
                                label="Members"
                                to={tenantPaths.members(tenantSlug)}
                                icon={LuUserPlus}
                            />
                            <SidebarItem
                                label="Settings"
                                to={tenantPaths.settings(tenantSlug)}
                                icon={LuSettings}
                            />
                        </SidebarGroup>
                    )}

                    <SidebarGroup label="My Account">
                        <SidebarItem
                            label="Security"
                            to={accountsPaths.security(tenantSlug)}
                            icon={LuShield}
                        />
                        <SidebarItem
                            label="Preferences"
                            to={accountsPaths.preferences(tenantSlug)}
                            icon={LuSettings}
                        />
                    </SidebarGroup>
                </nav>
            </aside>
        </>
    );
};

export default Sidebar;