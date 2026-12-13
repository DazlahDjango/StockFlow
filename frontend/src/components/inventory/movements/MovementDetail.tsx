import { type FC } from "react";
import type { StockMovement } from "@/types/inventory";
import MovementDirectionBadge from "../common/MovementDirectionBadge";
import MovementTypeBadge from "../common/MovementTypeBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface MovementDetailProps {
    movement: StockMovement;
}

export const MovementDetail: FC<MovementDetailProps> = ({ movement }) => {
    return (
        <div className="inv-detail-view">
            <div className="inv-detail-header inv-flex inv-justify-between inv-items-start">
                <div>
                    <h2 className="inv-heading-2 inv-flex inv-items-center inv-gap-2">
                        Movement <span className="inv-font-mono inv-text-muted">{movement.id.split("-")[0]}</span>
                    </h2>
                    <div className="inv-flex inv-gap-2 inv-mt-2">
                        <MovementTypeBadge type={movement.movement_type} />
                        <MovementDirectionBadge direction={movement.direction} />
                    </div>
                </div>
                <div className="inv-text-right">
                    <div className="inv-text-sm inv-text-muted">Quantity</div>
                    <div className="inv-heading-2">
                        <QuantityDisplay quantity={movement.quantity} direction={movement.direction} />
                    </div>
                </div>
            </div>

            <div className="inv-grid-2 inv-mt-6">
                <div className="inv-card">
                    <h4 className="inv-card-title">Reference Details</h4>
                    <dl className="inv-dl inv-mt-4">
                        <div className="inv-dl-row">
                            <dt>Reference Type</dt>
                            <dd className="inv-font-mono">{movement.reference_type}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Reference ID</dt>
                            <dd className="inv-font-mono">{movement.reference_id}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Occurred At</dt>
                            <dd>{new Date(movement.occurred_at).toLocaleString()}</dd>
                        </div>
                    </dl>
                </div>

                <div className="inv-card">
                    <h4 className="inv-card-title">Audit Details</h4>
                    <dl className="inv-dl inv-mt-4">
                        <div className="inv-dl-row">
                            <dt>Idempotency Key</dt>
                            <dd className="inv-font-mono inv-text-sm">{movement.idempotency_key}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Created By</dt>
                            <dd className="inv-font-mono">{movement.created_by || "System"}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Created At</dt>
                            <dd>{new Date(movement.created_at).toLocaleString()}</dd>
                        </div>
                    </dl>
                </div>
            </div>

            {movement.note && (
                <div className="inv-card inv-mt-4">
                    <h4 className="inv-card-title">Note</h4>
                    <p className="inv-mt-2 inv-text-secondary">{movement.note}</p>
                </div>
            )}
        </div>
    );
};

export default MovementDetail;