import React from "react";
import { Link } from "react-router-dom";
import {
    LuBoxes,
    LuLayoutDashboard,
    LuPackage,
    LuUsers,
    LuShield,
    LuSettings,
    LuTruck,
    LuWarehouse,
    LuUserPlus,
    LuTags,
    LuRuler,
    LuSlidersHorizontal,
    LuShoppingCart,
    LuRotateCcw,
    LuChartNoAxesCombined,
    LuCalendarClock,
    LuClipboardList,
    LuPackageCheck,
    LuStickyNote,
    LuShieldCheck,
    LuListChecks,
    LuHash,
    LuFileText,
    LuArrowLeftRight,
    LuTrendingDown,
    LuMapPin,
    LuRefreshCw,
    LuActivity,
} from "react-icons/lu";
import { FileBarChart, Bookmark, Download, BarChart3, LineChart, Search, Warehouse, Activity, ClipboardList, Truck } from "lucide-react";
import { useActiveTenant } from "@/contexts/tenants";
import { useTenantSlug } from "@/hooks/tenants";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";
import { accountsPaths } from "@/constants/routes/accounts";
import { warehousePaths } from "@/constants/routes/warehouse";
import { tenantPaths } from "@/constants/routes/tenants";
import { catalogPaths } from "@/constants/routes/catalog";
import { suppliersPaths } from "@/constants/routes/suppliers";
import { salesPaths } from "@/constants/routes/sales";
import { procurementPaths } from "@/constants/routes/procurement";
import { inventoryPaths } from "@/constants/routes/inventory";
import { reportingPaths } from "@/constants/routes/reporting";
import SidebarItem from "./SidebarItem";
import SidebarGroup from "./SidebarGroup";

interface SidebarProps {
    isOpen: boolean;
    onClose: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isOpen, onClose }) => {
    const tenantSlug = useTenantSlug() ?? "";
    const { isOwner, isAdmin } = useActiveTenant();
    const { user } = useCurrentUser();

    if (!user || !tenantSlug) return null;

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
                        <SidebarItem label="Dashboard" to={tenantPaths.dashboard(tenantSlug)} icon={LuLayoutDashboard} end />
                    </SidebarGroup>

                    <SidebarGroup label="Sales">
                        <SidebarItem label="Orders" to={salesPaths.orders(tenantSlug)} icon={LuShoppingCart} />
                        <SidebarItem label="Customers" to={salesPaths.customers(tenantSlug)} icon={LuUsers} />
                        <SidebarItem label="Availability" to={salesPaths.availability(tenantSlug)} icon={LuCalendarClock} />
                        <SidebarItem label="Reservations" to={salesPaths.reservations(tenantSlug)} icon={LuClipboardList} />
                        <SidebarItem label="Fulfilments" to={salesPaths.fulfilments(tenantSlug)} icon={LuPackageCheck} />
                        <SidebarItem label="Dispatches" to={salesPaths.dispatches(tenantSlug)} icon={LuTruck} />
                        <SidebarItem label="Returns" to={salesPaths.returns(tenantSlug)} icon={LuRotateCcw} />
                    </SidebarGroup>

                    <SidebarGroup label="Inventory">
                        <SidebarItem label="Stock Dashboard" to={inventoryPaths.dashboard(tenantSlug)} icon={LuLayoutDashboard} end />
                        <SidebarItem label="Movements" to={inventoryPaths.movements(tenantSlug)} icon={LuActivity} />
                        <SidebarItem label="Balances" to={inventoryPaths.balances(tenantSlug)} icon={LuMapPin} />
                        <SidebarItem label="Transfers" to={inventoryPaths.transfers(tenantSlug)} icon={LuArrowLeftRight} />
                        <SidebarItem label="Adjustments" to={inventoryPaths.adjustments(tenantSlug)} icon={LuTrendingDown} />
                        <SidebarItem label="Counts" to={inventoryPaths.counts(tenantSlug)} icon={LuListChecks} />
                        <SidebarItem label="Reconciliation" to={inventoryPaths.reconciliation(tenantSlug)} icon={LuRefreshCw} />
                        <SidebarItem label="Reasons" to={inventoryPaths.reasons(tenantSlug)} icon={LuFileText} />
                    </SidebarGroup>

                    <SidebarGroup label="Catalog">
                        <SidebarItem label="Products" to={catalogPaths.products(tenantSlug)} icon={LuPackage} />
                        <SidebarItem label="Categories" to={catalogPaths.categories(tenantSlug)} icon={LuTags} />
                        <SidebarItem label="Attributes" to={catalogPaths.productAttributes(tenantSlug)} icon={LuSlidersHorizontal} />
                        <SidebarItem label="Units of Measure" to={catalogPaths.unitsOfMeasure(tenantSlug)} icon={LuRuler} />
                    </SidebarGroup>

                    <SidebarGroup label="Warehouses & Suppliers">
                        <SidebarItem label="Warehouses" to={warehousePaths.warehouses(tenantSlug)} icon={LuWarehouse} />
                        <SidebarItem label="Suppliers" to={suppliersPaths.root(tenantSlug)} icon={LuTruck} />
                        {(isOwner || isAdmin || isPlatformStaff) && (
                            <>
                                <SidebarItem label="Supplier Categories" to={suppliersPaths.categories(tenantSlug)} icon={LuTags} />
                                <SidebarItem label="Supplier Settings" to={suppliersPaths.settings(tenantSlug)} icon={LuSettings} />
                            </>
                        )}
                    </SidebarGroup>

                    <SidebarGroup label="Procurement">
                        <SidebarItem label="Requests" to={procurementPaths.requests(tenantSlug)} icon={LuClipboardList} />
                        <SidebarItem label="Orders" to={procurementPaths.orders(tenantSlug)} icon={LuShoppingCart} />
                        <SidebarItem label="Receipts" to={procurementPaths.receipts(tenantSlug)} icon={LuTruck} />
                        <SidebarItem label="Approvals" to={procurementPaths.approvals(tenantSlug)} icon={LuListChecks} />
                        <SidebarItem label="Sequences" to={procurementPaths.sequences(tenantSlug)} icon={LuHash} />
                        <SidebarItem label="Supplier references" to={procurementPaths.supplierReferences(tenantSlug)} icon={LuFileText} />
                    </SidebarGroup>

                    <SidebarGroup label="Reporting & Analytics">
                        <SidebarItem label="Dashboard" to={reportingPaths.dashboard(tenantSlug)} icon={BarChart3} />
                        <SidebarItem label="Reports" to={reportingPaths.reports(tenantSlug)} icon={Search} />
                        <SidebarItem label="Movements" to={reportingPaths.movements(tenantSlug)} icon={Activity} />
                        <SidebarItem label="Sales Analytics" to={reportingPaths.salesAnalytics(tenantSlug)} icon={LineChart} />
                        <SidebarItem label="Supplier Analytics" to={reportingPaths.supplierAnalytics(tenantSlug)} icon={Truck} />
                        <SidebarItem label="Procurement Analytics" to={reportingPaths.procurementAnalytics(tenantSlug)} icon={ClipboardList} />
                        <SidebarItem label="Inventory Analytics" to={reportingPaths.inventoryAnalytics(tenantSlug)} icon={Warehouse} />
                        <SidebarItem label="Activity" to={reportingPaths.activity(tenantSlug)} icon={Activity} />
                        <SidebarItem label="Exports" to={reportingPaths.exports(tenantSlug)} icon={Download} />
                        <SidebarItem label="Saved Reports" to={reportingPaths.savedReports(tenantSlug)} icon={Bookmark} />
                    </SidebarGroup>

                    <SidebarGroup label="Analytics">
                        <SidebarItem label="Sales Reports" to={salesPaths.reports(tenantSlug)} icon={FileBarChart} />
                        <SidebarItem label="Sales Analytics" to={salesPaths.reports(tenantSlug)} icon={LuChartNoAxesCombined} />
                    </SidebarGroup>

                    <SidebarGroup label="Operations">
                        <SidebarItem label="Sales Policies" to={salesPaths.policies(tenantSlug)} icon={LuShieldCheck} />
                        <SidebarItem label="Sales Notes" to={salesPaths.notes(tenantSlug)} icon={LuStickyNote} />
                    </SidebarGroup>

                    {(isOwner || isAdmin || isPlatformStaff) && (
                        <SidebarGroup label="Administration">
                            <SidebarItem label="Users" to={accountsPaths.users(tenantSlug)} icon={LuUsers} />
                            <SidebarItem label="Roles" to={accountsPaths.roles(tenantSlug)} icon={LuShield} />
                            <SidebarItem label="Members" to={tenantPaths.members(tenantSlug)} icon={LuUserPlus} />
                            <SidebarItem label="Settings" to={tenantPaths.settings(tenantSlug)} icon={LuSettings} />
                        </SidebarGroup>
                    )}

                    <SidebarGroup label="My Account">
                        <SidebarItem label="Security" to={accountsPaths.security(tenantSlug)} icon={LuShield} />
                        <SidebarItem label="Preferences" to={accountsPaths.preferences(tenantSlug)} icon={LuSettings} />
                    </SidebarGroup>
                </nav>
            </aside>
        </>
    );
};

export default Sidebar;