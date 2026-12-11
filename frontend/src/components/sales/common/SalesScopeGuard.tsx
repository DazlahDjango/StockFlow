// frontend/src/components/sales/common/SalesScopeGuard.tsx

import type { ReactNode } from "react";
import { Lock } from "lucide-react";
import { useSalesActor } from "@/hooks/sales";
import type { SalesPermissionCode } from "@/types/sales";

interface SalesScopeGuardProps {
    permissions: SalesPermissionCode[];
    requireAll?: boolean;
    children: ReactNode;
    fallback?: ReactNode;
}

export const SalesScopeGuard = ({ permissions, requireAll = false, children, fallback }: SalesScopeGuardProps) => {
    const { can, canAny } = useSalesActor();
    const hasAccess = requireAll ? permissions.every((p) => can(p)) : canAny(permissions);

    if (!hasAccess) {
        if (fallback) return <>{fallback}</>;
        return (
            <div className="sls-scope-denied">
                <Lock size={24} className="sls-scope-denied-icon" />
                <span>You do not have permission to view this section.</span>
            </div>
        );
    }
    return <>{children}</>;
};

export default SalesScopeGuard;