// frontend/src/components/suppliers/common/SupplierPermissionGuard.tsx

import type { ReactNode } from "react";
import type { SupplierPermissionActor } from "@/utils/suppliers";
import { actorHasPermission } from "@/utils/suppliers";

interface SupplierPermissionGuardProps {
    actor?: SupplierPermissionActor;
    permission: string;
    children: ReactNode;
    fallback?: ReactNode;
}

const SupplierPermissionGuard = ({ actor, permission, children, fallback = null }: SupplierPermissionGuardProps) => {
    const hasAccess = actorHasPermission(actor, permission);

    if (!hasAccess) {
        return <>{fallback}</>;
    }

    return <>{children}</>;
};

export default SupplierPermissionGuard;