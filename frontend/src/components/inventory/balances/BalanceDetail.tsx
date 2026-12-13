import { type FC } from "react";
import type { StockBalance } from "@/types/inventory";
import AvailabilityBadge from "../common/AvailabilityBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface BalanceDetailProps {
    balance: StockBalance;
}

export const BalanceDetail: FC<BalanceDetailProps> = ({ balance }) => {
    return (
        <div className="inv-detail-view">
            <div className="inv-detail-header inv-flex inv-justify-between inv-items-start">
                <div>
                    <h2 className="inv-heading-2">Stock Balance</h2>
                    <div className="inv-text-muted inv-font-mono inv-mt-1">ID: {balance.id}</div>
                </div>
                <AvailabilityBadge available={balance.available} />
            </div>

            <div className="inv-grid-3 inv-mt-6">
                <div className="inv-card inv-text-center">
                    <div className="inv-text-sm inv-text-secondary">Quantity On Hand</div>
                    <div className="inv-heading-2 inv-mt-2">
                        <QuantityDisplay quantity={balance.quantity_on_hand} />
                    </div>
                </div>
                <div className="inv-card inv-text-center">
                    <div className="inv-text-sm inv-text-secondary">Quantity Reserved</div>
                    <div className="inv-heading-2 inv-mt-2 inv-text-warning">
                        <QuantityDisplay quantity={balance.quantity_reserved} direction="out" />
                    </div>
                </div>
                <div className="inv-card inv-text-center">
                    <div className="inv-text-sm inv-text-secondary">Available to Promise</div>
                    <div className="inv-heading-2 inv-mt-2 inv-text-success">
                        {balance.available}
                    </div>
                </div>
            </div>

            <div className="inv-grid-2 inv-mt-6">
                <div className="inv-card">
                    <h4 className="inv-card-title">Identifiers</h4>
                    <dl className="inv-dl inv-mt-4">
                        <div className="inv-dl-row">
                            <dt>Product ID</dt>
                            <dd className="inv-font-mono">{balance.product}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Warehouse ID</dt>
                            <dd className="inv-font-mono">{balance.warehouse}</dd>
                        </div>
                    </dl>
                </div>

                <div className="inv-card">
                    <h4 className="inv-card-title">Audit Details</h4>
                    <dl className="inv-dl inv-mt-4">
                        <div className="inv-dl-row">
                            <dt>Last Movement ID</dt>
                            <dd className="inv-font-mono">{balance.last_movement || "None"}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Last Updated</dt>
                            <dd>{new Date(balance.updated_at).toLocaleString()}</dd>
                        </div>
                    </dl>
                </div>
            </div>
        </div>
    );
};

export default BalanceDetail;