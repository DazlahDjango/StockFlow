// frontend/src/components/sales/common/OrderPriorityBadge.tsx

import type { ReactNode } from "react";
import { ArrowDown, ArrowRight, ArrowUp, Flame } from "lucide-react";
import { describeOrderPriority } from "@/utils/sales";
import type { SalesOrderPriority } from "@/types/sales";
import { SalesStatusTag } from "./SalesStatusTag";

interface OrderPriorityBadgeProps {
    priority: SalesOrderPriority;
    size?: "sm" | "md" | "lg";
    showIcon?: boolean;
}

const priorityIcons: Record<SalesOrderPriority, ReactNode> = {
    low: <ArrowDown size={12} />,
    normal: <ArrowRight size={12} />,
    high: <ArrowUp size={12} />,
    urgent: <Flame size={12} />,
};

export const OrderPriorityBadge = ({ priority, size = "md", showIcon = true }: OrderPriorityBadgeProps) => {
    const descriptor = describeOrderPriority(priority);
    return (
        <SalesStatusTag
            descriptor={descriptor}
            size={size}
            showDot={false}
            icon={showIcon ? priorityIcons[priority] : undefined}
        />
    );
};

export default OrderPriorityBadge;