import type { GoodsReceiptStatus } from "@/types/procurement";
import { goodsReceiptStatusLabel, statusTone } from "@/utils/procurement";

interface GoodsReceiptStatusBadgeProps {
    status: GoodsReceiptStatus;
    className?: string;
}

export const GoodsReceiptStatusBadge = ({ status, className }: GoodsReceiptStatusBadgeProps) => {
    const tone = statusTone(status);
    return (
        <span className={`proc-badge proc-badge--${tone} ${className ?? ""}`.trim()} data-status={status}>
            {goodsReceiptStatusLabel(status)}
        </span>
    );
};

export default GoodsReceiptStatusBadge;