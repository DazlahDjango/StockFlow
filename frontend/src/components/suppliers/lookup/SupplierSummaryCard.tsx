// frontend/src/components/suppliers/lookup/SupplierSummaryCard.tsx

import type { SupplierSummary } from "@/types/suppliers";
import { SupplierStatusBadge, SupplierRiskBadge, SupplierAvatar, SupplierCodeCopyButton } from "../common";
import { formatSupplierDate } from "@/utils/suppliers";
import { LuMapPin, LuTag, LuLayers } from "react-icons/lu";

interface SupplierSummaryCardProps {
    summary: SupplierSummary;
}

const SupplierSummaryCard = ({ summary }: SupplierSummaryCardProps) => {
    return (
        <div className="sup-summary-card">
            <div className="sup-summary-card__header">
                <SupplierAvatar name={summary.name} size="lg" />
                <div className="sup-summary-card__title-group">
                    <h3 className="sup-summary-card__title">{summary.name}</h3>
                    <SupplierCodeCopyButton code={summary.code} />
                </div>
            </div>

            <div className="sup-summary-card__badges">
                <SupplierStatusBadge status={summary.status} />
                <SupplierRiskBadge risk={summary.risk_level} />
            </div>

            <div className="sup-summary-card__grid">
                <div className="sup-summary-card__row">
                    <LuLayers size={14} className="sup-text-muted" />
                    <span>Type: {summary.type}</span>
                </div>
                <div className="sup-summary-card__row">
                    <LuMapPin size={14} className="sup-text-muted" />
                    <span>{summary.country} ({summary.currency})</span>
                </div>
            </div>

            <div className="sup-summary-card__stats">
                <div className="sup-summary-card__stat">
                    <span className="sup-stat-value">{summary.contact_count}</span>
                    <span className="sup-stat-label">Contacts</span>
                </div>
                <div className="sup-summary-card__stat">
                    <span className="sup-stat-value">{summary.address_count}</span>
                    <span className="sup-stat-label">Addresses</span>
                </div>
                <div className="sup-summary-card__stat">
                    <span className="sup-stat-value">{summary.document_count}</span>
                    <span className="sup-stat-label">Documents</span>
                </div>
                <div className="sup-summary-card__stat">
                    <span className="sup-stat-value">{summary.bank_account_count}</span>
                    <span className="sup-stat-label">Bank Accounts</span>
                </div>
            </div>

            {(summary.tags.length > 0 || summary.capabilities.length > 0) && (
                <div className="sup-summary-card__tags">
                    {summary.tags.map(tag => (
                        <span key={tag} className="sup-chip sup-chip--sm"><LuTag size={10} /> {tag}</span>
                    ))}
                </div>
            )}

            <div className="sup-summary-card__footer">
                <span className="sup-text-xs sup-text-muted">Supplier since {formatSupplierDate(summary.created_at)}</span>
            </div>
        </div>
    );
};

export default SupplierSummaryCard;