// frontend/src/components/sales/common/CustomerBadge.tsx

import type { ReactNode } from "react";
import { Building2, User, Landmark, HeartHandshake } from "lucide-react";
import type { CustomerType, CustomerTier } from "@/types/sales";
import { describeCustomerType, describeCustomerTier } from "@/utils/sales";

interface CustomerBadgeProps {
    type?: CustomerType;
    tier?: CustomerTier;
    size?: "sm" | "md";
}

const typeIcons: Record<CustomerType, ReactNode> = {
    individual: <User size={12} />,
    business: <Building2 size={12} />,
    government: <Landmark size={12} />,
    non_profit: <HeartHandshake size={12} />,
};

export const CustomerBadge = ({ type, tier, size = "sm" }: CustomerBadgeProps) => {
    if (!type && !tier) return null;

    const sizeClass = `sls-badge-${size}`;
    const typeInfo = type ? describeCustomerType(type) : null;
    const tierInfo = tier ? describeCustomerTier(tier) : null;

    return (
        <div className="sls-customer-badge-group">
            {typeInfo && (
                <span className={`sls-customer-badge sls-tag-${typeInfo.tone} ${sizeClass}`}>
                    {typeIcons[type!]}
                    <span className="sls-badge-label">{typeInfo.label}</span>
                </span>
            )}
            {tierInfo && (
                <span className={`sls-customer-badge sls-tag-${tierInfo.tone} ${sizeClass}`}>
                    <span className="sls-badge-label">{tierInfo.label}</span>
                </span>
            )}
        </div>
    );
};

export default CustomerBadge;