// frontend/src/components/reporting/reports/ReportDefinitionCard.tsx

import { ArrowRight } from "lucide-react";
import ReportKeyBadge from "./ReportKeyBadge";
import type { ReportCatalogEntry } from "@/services/reporting";

export interface ReportDefinitionCardProps {
    definition: ReportCatalogEntry;
    onSelect?: (key: string) => void;
    className?: string;
}

const ReportDefinitionCard = ({ definition, onSelect, className = "" }: ReportDefinitionCardProps) => {
    const Tag = onSelect ? "button" : "div";
    return (
        <Tag
            type={onSelect ? "button" : undefined}
            className={`rpt-report-card ${onSelect ? "rpt-report-card--clickable" : ""} ${className}`.trim()}
            onClick={onSelect ? () => onSelect(definition.key) : undefined}
        >
            <div className="rpt-report-card__top">
                <span className="rpt-report-card__label">{definition.label || definition.key}</span>
                {onSelect && <ArrowRight size={14} />}
            </div>
            <ReportKeyBadge reportKey={definition.key} />
            {definition.description && <p className="rpt-report-card__description">{definition.description}</p>}
            {definition.warehouse_scope && <span className="rpt-report-card__tag">Warehouse-scoped</span>}
        </Tag>
    );
};

export default ReportDefinitionCard;