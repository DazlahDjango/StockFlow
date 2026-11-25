import type { TenantRole } from "@/types/tenants";

const LABELS: Record<TenantRole, string> = {
    owner: "Owner",
    admin: "Admin",
    operations_manager: "Operations Manager",
    inventory_controller: "Inventory Controller",
    warehouse_manager: "Warehouse Manager",
    warehouse_staff: "Warehouse Staff",
    procurement_officer: "Procurement Officer",
    sales_representative: "Sales Representative",
    finance: "Finance",
    auditor: "Auditor",
};

const VARIANTS: Record<TenantRole, string> = {
    owner: "sf-badge sf-badge--violet",
    admin: "sf-badge sf-badge--violet-soft",
    operations_manager: "sf-badge sf-badge--info",
    inventory_controller: "sf-badge sf-badge--info",
    warehouse_manager: "sf-badge sf-badge--neutral",
    warehouse_staff: "sf-badge sf-badge--neutral",
    procurement_officer: "sf-badge sf-badge--neutral",
    sales_representative: "sf-badge sf-badge--neutral",
    finance: "sf-badge sf-badge--neutral",
    auditor: "sf-badge sf-badge--muted",
};

export const RoleBadge = ({ role }: { role: TenantRole }) => {
    return <span className={VARIANTS[role] ?? "sf-badge sf-badge--neutral"}>{LABELS[role] ?? role}</span>;
};