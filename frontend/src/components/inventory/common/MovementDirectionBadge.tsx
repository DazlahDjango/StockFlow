import { type FC } from "react";
import type { MovementDirection } from "@/types/inventory";
import { ArrowDownRight, ArrowUpRight, Minus } from "lucide-react";

interface MovementDirectionBadgeProps {
    direction: MovementDirection;
}

export const MovementDirectionBadge: FC<MovementDirectionBadgeProps> = ({ direction }) => {
    switch (direction) {
        case "in":
            return (
                <span className="inv-badge inv-badge-success inv-inline-flex inv-items-center inv-gap-1">
                    <ArrowDownRight size={14} /> Inbound
                </span>
            );
        case "out":
            return (
                <span className="inv-badge inv-badge-danger inv-inline-flex inv-items-center inv-gap-1">
                    <ArrowUpRight size={14} /> Outbound
                </span>
            );
        case "neutral":
        default:
            return (
                <span className="inv-badge inv-badge-neutral inv-inline-flex inv-items-center inv-gap-1">
                    <Minus size={14} /> Neutral
                </span>
            );
    }
};

export default MovementDirectionBadge;