// frontend/src/components/suppliers/quotas/QuotaList.tsx

import { useState } from "react";
import type { SupplierQuota } from "@/types/suppliers";
import QuotaCard from "./QuotaCard";
import QuotaTable from "./QuotaTable";
import { SupplierLoadingSkeleton } from "../common";
import { LuLayoutGrid, LuList } from "react-icons/lu";

interface QuotaListProps {
    quotas: SupplierQuota[];
    loading?: boolean;
    onEditLimit?: (quota: SupplierQuota) => void;
    onReset?: (quota: SupplierQuota) => void;
}

const QuotaList = ({ quotas, loading = false, onEditLimit, onReset }: QuotaListProps) => {
    const [viewMode, setViewMode] = useState<"table" | "grid">("table");

    if (loading) {
        return <SupplierLoadingSkeleton type={viewMode === "table" ? "table" : "card"} rows={4} />;
    }

    return (
        <div className="sup-list">
            <div className="sup-list__toolbar">
                <span className="sup-text-sm sup-text-muted">View as:</span>
                <div className="sup-flex-align-center sup-gap-1">
                    <button
                        type="button"
                        className={`sup-icon-btn ${viewMode === "table" ? "sup-icon-btn--active" : ""}`}
                        onClick={() => setViewMode("table")}
                    >
                        <LuList size={16} />
                    </button>
                    <button
                        type="button"
                        className={`sup-icon-btn ${viewMode === "grid" ? "sup-icon-btn--active" : ""}`}
                        onClick={() => setViewMode("grid")}
                    >
                        <LuLayoutGrid size={16} />
                    </button>
                </div>
            </div>

            {viewMode === "table" ? (
                <QuotaTable quotas={quotas} onEditLimit={onEditLimit} onReset={onReset} />
            ) : (
                <div className="sup-grid">
                    {quotas.map((quota) => (
                        <QuotaCard
                            key={quota.key}
                            quota={quota}
                            onEditLimit={onEditLimit ? () => onEditLimit(quota) : undefined}
                        />
                    ))}
                </div>
            )}
        </div>
    );
};

export default QuotaList;