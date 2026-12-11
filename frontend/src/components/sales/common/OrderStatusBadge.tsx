// frontend/src/components/sales/common/OrderStatusBadge.tsx

import { SalesStatusTag } from "./SalesStatusTag";
import { describeOrderStatus } from "@/utils/sales";
import type { SalesOrderStatus } from "@/types/sales";

interface OrderStatusBadgeProps {
    status: SalesOrderStatus;
    size?: "sm" | "md" | "lg";
}

export const OrderStatusBadge = ({ status, size = "md" }: OrderStatusBadgeProps) => {
    return <SalesStatusTag descriptor={describeOrderStatus(status)} size={size} />;
};

export default OrderStatusBadge;