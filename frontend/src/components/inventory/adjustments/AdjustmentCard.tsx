import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockAdjustment } from "@/types/inventory";
import AdjustmentStatusBadge from "../common/AdjustmentStatusBadge";
import QuantityDisplay from "../common/QuantityDisplay";
import { MapPin } from "lucide-react";

interface AdjustmentCardProps {
    adjustment: StockAdjustment;
}

export const AdjustmentCard: FC<AdjustmentCardProps> = ({ adjustment }) => {
    return (
        <div className="inv-card inv-adjustment-card">
            <div className="inv-card-header inv-flex inv-justify-between inv-items-start">
                <div className="inv-flex inv-items-center inv-gap-2 inv-text-sm inv-text-secondary">
                    <MapPin size={14} />
                    <span>{adjustment.warehouse}</span>
                </div>
                <AdjustmentStatusBadge status={adjustment.status} />
            </div>
            <div className="inv-card-body inv-mt-4">
                <div className="inv-flex inv-justify-between inv-items-center inv-bg-surface-elevated inv-p-3 inv-rounded-md">
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Total Quantity</div>
                        <QuantityDisplay quantity={adjustment.lines.reduce((acc, l) => acc + Number(l.quantity), 0).toString()} />
                    </div>
                    <div className="inv-text-right">
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Lines</div>
                        <div className="inv-font-medium">{adjustment.lines.length}</div>
                    </div>
                </div>
                {adjustment.note && (
                    <p className="inv-text-sm inv-text-muted inv-mt-3 inv-italic">"{adjustment.note}"</p>
                )}
            </div>
            <div className="inv-card-footer inv-mt-4 inv-flex inv-justify-end">
                <Link to={`${adjustment.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
                    View Details
                </Link>
            </div>
        </div>
    );
};

export default AdjustmentCard;