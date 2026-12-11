// frontend/src/components/sales/common/CustomerStatusBadge.tsx

import { SalesStatusTag } from "./SalesStatusTag";
import { describeCustomerStatus } from "@/utils/sales";
import type { CustomerStatus } from "@/types/sales";

interface CustomerStatusBadgeProps {
    status: CustomerStatus;
    size?: "sm" | "md" | "lg";
}

export const CustomerStatusBadge = ({ status, size = "md" }: CustomerStatusBadgeProps) => {
    return <SalesStatusTag descriptor={describeCustomerStatus(status)} size={size} />;
};

export default CustomerStatusBadge;