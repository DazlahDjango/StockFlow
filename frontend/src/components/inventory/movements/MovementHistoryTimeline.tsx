import { type FC } from "react";
import { Link } from "react-router-dom";
import type { MovementHistoryEntry } from "@/types/inventory";
import MovementDirectionBadge from "../common/MovementDirectionBadge";
import QuantityDisplay from "../common/QuantityDisplay";

interface MovementHistoryTimelineProps {
    history: MovementHistoryEntry[];
    loading?: boolean;
}

export const MovementHistoryTimeline: FC<MovementHistoryTimelineProps> = ({ history, loading }) => {
    if (loading) return <div className="inv-text-muted">Loading history...</div>;
    if (!history || history.length === 0) return <div className="inv-text-muted">No movement history found.</div>;

    return (
        <div className="inv-timeline">
            {history.map((entry) => (
                <div key={entry.movement_id} className="inv-timeline-item">
                    <div className="inv-timeline-marker" />
                    <div className="inv-timeline-content inv-card">
                        <div className="inv-flex inv-justify-between inv-items-start">
                            <div>
                                <div className="inv-flex inv-gap-2 inv-items-center">
                                    <MovementDirectionBadge direction={entry.direction} />
                                    <span className="inv-text-sm inv-text-muted inv-font-mono">
                                        {entry.reference_type}:{entry.reference_id}
                                    </span>
                                </div>
                                <div className="inv-text-xs inv-text-muted inv-mt-1">
                                    {new Date(entry.occurred_at).toLocaleString()}
                                </div>
                            </div>
                            <div className="inv-text-right">
                                <QuantityDisplay quantity={entry.quantity} direction={entry.direction} />
                                <Link to={`/movements/${entry.movement_id}`} className="inv-text-sm inv-text-primary inv-mt-1 inv-block">
                                    View Movement
                                </Link>
                            </div>
                        </div>
                    </div>
                </div>
            ))}
        </div>
    );
};

export default MovementHistoryTimeline;