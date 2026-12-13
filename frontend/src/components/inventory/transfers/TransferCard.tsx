import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockTransfer } from "@/types/inventory";
import TransferStatusBadge from "../common/TransferStatusBadge";
import QuantityDisplay from "../common/QuantityDisplay";
import { ArrowRight, MapPin } from "lucide-react";

interface TransferCardProps {
    transfer: StockTransfer;
}

export const TransferCard: FC<TransferCardProps> = ({ transfer }) => {
    return (
        <div className="inv-card inv-transfer-card">
            <div className="inv-card-header inv-flex inv-justify-between inv-items-start">
                <div className="inv-flex inv-items-center inv-gap-2 inv-text-sm inv-text-secondary">
                    <MapPin size={14} />
                    <span>{transfer.source_warehouse}</span>
                    <ArrowRight size={14} className="inv-text-muted" />
                    <span>{transfer.destination_warehouse}</span>
                </div>
                <TransferStatusBadge status={transfer.status} />
            </div>
            <div className="inv-card-body inv-mt-4">
                <div className="inv-flex inv-justify-between inv-items-center inv-bg-surface-elevated inv-p-3 inv-rounded-md">
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Total Quantity</div>
                        <QuantityDisplay quantity={transfer.lines.reduce((acc, l) => acc + Number(l.quantity), 0).toString()} />
                    </div>
                    <div className="inv-text-right">
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Lines</div>
                        <div className="inv-font-medium">{transfer.lines.length}</div>
                    </div>
                </div>
                {transfer.note && (
                    <p className="inv-text-sm inv-text-muted inv-mt-3 inv-italic">"{transfer.note}"</p>
                )}
            </div>
            <div className="inv-card-footer inv-mt-4 inv-flex inv-justify-end">
                <Link to={`${transfer.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
                    View Details
                </Link>
            </div>
        </div>
    );
};

export default TransferCard;