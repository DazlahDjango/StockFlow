import { type FC } from "react";
import type { StockMovementReason } from "@/types/inventory";
import ReasonCard from "./ReasonCard";
import ReasonTable from "./ReasonTable";

interface ReasonListProps {
    reasons: StockMovementReason[];
    viewMode: "table" | "card";
    loading: boolean;
    onEdit: (reason: StockMovementReason) => void;
    onDelete: (reason: StockMovementReason) => void;
    onToggle: (reason: StockMovementReason) => void;
}

export const ReasonList: FC<ReasonListProps> = ({ reasons, viewMode, loading, onEdit, onDelete, onToggle }) => {
    if (loading) {
        return <div className="inv-loading-state">Loading reasons...</div>;
    }

    if (viewMode === "table") {
        return <ReasonTable reasons={reasons} onEdit={onEdit} onDelete={onDelete} onToggle={onToggle} />;
    }

    return (
        <div className="inv-grid-cards">
            {reasons.map((reason) => (
                <ReasonCard key={reason.id} reason={reason} onEdit={onEdit} onDelete={onDelete} onToggle={onToggle} />
            ))}
        </div>
    );
};

export default ReasonList;