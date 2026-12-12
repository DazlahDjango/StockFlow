// frontend/src/components/suppliers/contacts/ContactRoleBadge.tsx

import type { SupplierContactRole } from "@/types/suppliers";

interface ContactRoleBadgeProps {
    role: SupplierContactRole;
}

const ROLE_LABELS: Record<SupplierContactRole, string> = {
    primary: "Primary",
    sales: "Sales",
    accounts: "Accounts",
    logistics: "Logistics",
    technical: "Technical",
    escalation: "Escalation",
    other: "Other",
};

const ContactRoleBadge = ({ role }: ContactRoleBadgeProps) => {
    return (
        <span className={`sup-badge sup-badge--type sup-badge--role-${role}`}>
            {ROLE_LABELS[role] ?? role}
        </span>
    );
};

export default ContactRoleBadge;