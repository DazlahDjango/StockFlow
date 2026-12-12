// frontend/src/components/suppliers/common/SupplierDocumentExpiryBadge.tsx

import { AlertTriangle, Check, Clock } from "lucide-react";
import { documentDaysUntilExpiry } from "@/utils/suppliers";

interface SupplierDocumentExpiryBadgeProps {
    expiresAt: string | null;
}

const SupplierDocumentExpiryBadge = ({ expiresAt }: SupplierDocumentExpiryBadgeProps) => {
    if (!expiresAt) return null;

    const days = documentDaysUntilExpiry({ expires_at: expiresAt });

    if (days === null) return null;

    if (days < 0) {
        return (
            <span className="sup-badge sup-badge--danger sup-badge--inline">
                <AlertTriangle size={12} /> Expired
            </span>
        );
    }

    if (days === 0) {
        return (
            <span className="sup-badge sup-badge--warning sup-badge--inline">
                <Clock size={12} /> Expires today
            </span>
        );
    }

    if (days <= 30) {
        return (
            <span className="sup-badge sup-badge--warning sup-badge--inline">
                <Clock size={12} /> {days} days left
            </span>
        );
    }

    return (
        <span className="sup-badge sup-badge--success sup-badge--inline">
            <Check size={12} /> Valid
        </span>
    );
};

export default SupplierDocumentExpiryBadge;