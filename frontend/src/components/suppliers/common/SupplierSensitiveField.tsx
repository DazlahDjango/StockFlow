// frontend/src/components/suppliers/common/SupplierSensitiveField.tsx

import { useState } from "react";
import { LuEye, LuEyeOff } from "react-icons/lu";
import type { SupplierPermissionActor } from "@/utils/suppliers";
import { actorHasPermission } from "@/utils/suppliers";

interface SupplierSensitiveFieldProps {
    value: string;
    isMasked?: boolean;
    actor?: SupplierPermissionActor;
    requiredPermission?: string;
}

const SupplierSensitiveField = ({
    value,
    isMasked = true,
    actor,
    requiredPermission = "supplier.bank_account.view_sensitive"
}: SupplierSensitiveFieldProps) => {
    const [revealed, setRevealed] = useState(false);

    const canReveal = actorHasPermission(actor, requiredPermission);

    if (!isMasked) {
        return <span>{value}</span>;
    }

    return (
        <div className="sup-sensitive-field">
            <span>{revealed ? value : "•••• •••• ••••"}</span>
            {canReveal && (
                <button
                    type="button"
                    className="sup-icon-btn"
                    onClick={() => setRevealed(!revealed)}
                    title={revealed ? "Hide" : "Reveal"}
                    aria-label={revealed ? "Hide sensitive data" : "Reveal sensitive data"}
                >
                    {revealed ? <LuEyeOff size={16} /> : <LuEye size={16} />}
                </button>
            )}
        </div>
    );
};

export default SupplierSensitiveField;