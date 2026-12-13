import { type FC } from "react";
import type { StockMovement } from "@/types/inventory";
import MovementCard from "./MovementCard";
import MovementTable from "./MovementTable";

interface MovementListProps {
    movements: StockMovement[];
    viewMode: "table" | "card";
    loading: boolean;
}

export const MovementList: FC<MovementListProps> = ({ movements, viewMode, loading }) => {
    if (loading) {
        return <div className="inv-loading-state">Loading movements...</div>;
    }

    if (viewMode === "table") {
        return <MovementTable movements={movements} />;
    }

    return (
        <div className="inv-grid-cards">
            {movements.map((movement) => (
                <MovementCard key={movement.id} movement={movement} />
            ))}
        </div>
    );
};

export default MovementList;