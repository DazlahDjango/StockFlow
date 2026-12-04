import { Shield, User, Eye, ClipboardList } from "lucide-react";
import type { AssignmentRole } from "@/types/warehouse";

interface AssignmentRoleBadgeProps {
    role: AssignmentRole;
}

export const AssignmentRoleBadge = ({ role }: AssignmentRoleBadgeProps) => {
    const config = {
        manager: { label: "Manager", icon: Shield, className: "war-badge-primary" },
        supervisor: { label: "Supervisor", icon: Shield, className: "war-badge-accent" },
        operator: { label: "Operator", icon: User, className: "war-badge-neutral" },
        auditor: { label: "Auditor", icon: Eye, className: "war-badge-info" },
        viewer: { label: "Viewer", icon: Eye, className: "war-badge-muted" },
    };

    const fallback = { label: role.replace("_", " "), icon: ClipboardList, className: "war-badge-neutral" };
    const { label, icon: Icon, className } = (config as any)[role] || fallback;

    return (
        <span className={`war-badge ${className}`}>
            <Icon size={14} />
            <span>{label}</span>
        </span>
    );
};

export default AssignmentRoleBadge;