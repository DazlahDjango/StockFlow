import { type FC } from "react";
import { Link } from "react-router-dom";
import type { StockCount } from "@/types/inventory";
import CountStatusBadge from "../common/CountStatusBadge";
import { MapPin, ListChecks } from "lucide-react";

interface CountCardProps {
    count: StockCount;
}

export const CountCard: FC<CountCardProps> = ({ count }) => {
    return (
        <div className="inv-card inv-count-card">
            <div className="inv-card-header inv-flex inv-justify-between inv-items-start">
                <div className="inv-flex inv-items-center inv-gap-2 inv-text-sm inv-text-secondary">
                    <MapPin size={14} />
                    <span>{count.warehouse}</span>
                </div>
                <CountStatusBadge status={count.status} />
            </div>
            <div className="inv-card-body inv-mt-4">
                <div className="inv-flex inv-justify-between inv-items-center inv-bg-surface-elevated inv-p-3 inv-rounded-md">
                    <div>
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Lines to Count</div>
                        <div className="inv-font-medium inv-flex inv-items-center inv-gap-1">
                            <ListChecks size={14} className="inv-text-muted" />
                            {count.lines.length}
                        </div>
                    </div>
                    <div className="inv-text-right">
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Opened At</div>
                        <div className="inv-text-sm inv-text-secondary">{new Date(count.opened_at).toLocaleDateString()}</div>
                    </div>
                </div>
                {count.note && (
                    <p className="inv-text-sm inv-text-muted inv-mt-3 inv-italic">"{count.note}"</p>
                )}
            </div>
            <div className="inv-card-footer inv-mt-4 inv-flex inv-justify-end">
                <Link to={`${count.id}`} className="inv-btn inv-btn-ghost inv-btn-sm">
                    View Session
                </Link>
            </div>
        </div>
    );
};

export default CountCard;