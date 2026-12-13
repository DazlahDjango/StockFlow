import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockBalance } from "@/types/inventory";
import AvailabilityBadge from "../common/AvailabilityBadge";
import QuantityDisplay from "../common/QuantityDisplay";
import { MapPin, Package } from "lucide-react";

interface BalanceCardProps {
    balance: StockBalance;
}

export const BalanceCard: FC<BalanceCardProps> = ({ balance }) => {
    return (
        <div className="inv-card inv-balance-card">
            <div className="inv-card-header inv-flex inv-justify-between inv-items-start">
                <div className="inv-flex inv-items-center inv-gap-2">
                    <Package className="inv-text-muted" size={18} />
                    <span className="inv-font-medium">{balance.product}</span>
                </div>
                <AvailabilityBadge available={balance.available} />
            </div>
            <div className="inv-card-body inv-mt-4">
                <div className="inv-flex inv-items-center inv-gap-1 inv-text-sm inv-text-secondary inv-mb-4">
                    <MapPin size={14} />
                    <span>Warehouse: {balance.warehouse}</span>
                </div>

                <div className="inv-grid-3 inv-gap-2 inv-text-center inv-bg-surface-elevated inv-p-2 inv-rounded-md">
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">On Hand</div>
                        <QuantityDisplay quantity={balance.quantity_on_hand} />
                    </div>
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Reserved</div>
                        <QuantityDisplay quantity={balance.quantity_reserved} direction="out" />
                    </div>
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Available</div>
                        <div className="inv-font-medium">{balance.available}</div>
                    </div>
                </div>
            </div>
            <div className="inv-card-footer inv-mt-4 inv-flex inv-justify-end">
                <Link to={`${balance.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
                    View Ledger
                </Link>
            </div>
        </div>
    );
};

export default BalanceCard;