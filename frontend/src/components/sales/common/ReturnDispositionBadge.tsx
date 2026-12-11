// frontend/src/components/sales/common/ReturnDispositionBadge.tsx

import { SalesStatusTag } from "./SalesStatusTag";
import { describeReturnDisposition } from "@/utils/sales";
import type { ReturnDisposition } from "@/types/sales";

interface ReturnDispositionBadgeProps {
    disposition: ReturnDisposition;
    size?: "sm" | "md" | "lg";
}

export const ReturnDispositionBadge = ({ disposition, size = "md" }: ReturnDispositionBadgeProps) => {
    return <SalesStatusTag descriptor={describeReturnDisposition(disposition)} size={size} />;
};

export default ReturnDispositionBadge;