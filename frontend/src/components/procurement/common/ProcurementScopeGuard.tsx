import { type ReactNode } from "react";
import { ShieldAlert } from "lucide-react";
import { useProcurementScope } from "@/hooks/procurement";
import ProcurementEmptyState from "./ProcurementEmptyState";

interface ProcurementScopeGuardProps {
    tenantSlug: string | null | undefined;
    children: ReactNode;
    fallback?: ReactNode;
}

export const ProcurementScopeGuard = ({ tenantSlug, children, fallback }: ProcurementScopeGuardProps) => {
    const { isReady } = useProcurementScope(tenantSlug);

    if (!isReady) {
        return fallback ?? (
            <ProcurementEmptyState
                title="No tenant selected"
                description="Select a tenant workspace before using procurement."
                icon={<ShieldAlert size={28} />}
            />
        );
    }

    return <>{children}</>;
};

export default ProcurementScopeGuard;