import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockMovement } from "@/types/inventory";
import MovementDirectionBadge from "../common/MovementDirectionBadge";
import MovementTypeBadge from "../common/MovementTypeBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface MovementCardProps {
    movement: StockMovement;
}

export const MovementCard: FC<MovementCardProps> = ({ movement }) => {
    return (
        <div className="inv-card inv-movement-card">
            <div className="inv-card-header inv-flex inv-justify-between inv-items-start">
                <div>
                    <div className="inv-flex inv-items-center inv-gap-2 inv-mb-2">
                        <MovementTypeBadge type={movement.movement_type} />
                        <MovementDirectionBadge direction={movement.direction} />
                    </div>
                    <span className="inv-text-muted inv-text-sm inv-font-mono">
                        Ref: {movement.reference_type}:{movement.reference_id}
                    </span>
                </div>
                <div className="inv-text-right">
                    <QuantityDisplay quantity={movement.quantity} direction={movement.direction} />
                    <div className="inv-text-muted inv-text-xs inv-mt-1">
                        {new Date(movement.occurred_at).toLocaleDateString()}
                    </div>
                </div>
            </div>
            <div className="inv-card-body inv-mt-4 inv-flex inv-justify-between inv-items-center">
                <div className="inv-text-sm">
                    <span className="inv-text-secondary">Product:</span> {movement.product}
                </div>
                <Link to={`${movement.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
                    View Details
                </Link>
            </div>
        </div>
    );
};

export default MovementCard;