import { type FC, type ReactNode } from "react";
import { useInventoryContext } from "@/contexts/inventory";
import { Loader2 } from "lucide-react";

interface InventoryScopeGuardProps {
    children: ReactNode;
}

export const InventoryScopeGuard: FC<InventoryScopeGuardProps> = ({ children }) => {
    const { isBootstrapped } = useInventoryContext();

    if (!isBootstrapped) {
        return (
            <div className="inv-scope-guard-loading">
                <Loader2 className="inv-spin" size={32} />
                <span>Loading inventory context...</span>
            </div>
        );
    }

    return <>{children}</>;
};

export default InventoryScopeGuard;