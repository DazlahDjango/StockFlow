// frontend/src/components/suppliers/suppliers/SupplierCard.tsx

import type { SupplierListItem } from "@/types/suppliers";
import { SupplierAvatar, SupplierStatusBadge, SupplierRiskBadge, SupplierTypeBadge } from "../common";
import { LuMapPin, LuMail, LuPhone } from "react-icons/lu";
import { Link } from "react-router-dom";

interface SupplierCardProps {
    supplier: SupplierListItem;
}

const SupplierCard = ({ supplier }: SupplierCardProps) => {
    return (
        <div className="sup-card sup-card--interactive">
            <div className="sup-card__header">
                <SupplierAvatar name={supplier.name} size="lg" />
                <div className="sup-card__title-group">
                    <Link to={`/suppliers/${supplier.id}`} className="sup-card__title">
                        {supplier.name}
                    </Link>
                    <span className="sup-card__subtitle">{supplier.code}</span>
                </div>
            </div>

            <div className="sup-card__badges">
                <SupplierStatusBadge status={supplier.status} />
                <SupplierRiskBadge risk={supplier.risk_level} />
                <SupplierTypeBadge type={supplier.type} />
            </div>

            <div className="sup-card__body">
                {supplier.email && (
                    <div className="sup-card__row">
                        <LuMail size={14} className="sup-text-muted" />
                        <span>{supplier.email}</span>
                    </div>
                )}
                {supplier.phone && (
                    <div className="sup-card__row">
                        <LuPhone size={14} className="sup-text-muted" />
                        <span>{supplier.phone}</span>
                    </div>
                )}
                <div className="sup-card__row">
                    <LuMapPin size={14} className="sup-text-muted" />
                    <span>{supplier.country}</span>
                </div>
            </div>
        </div>
    );
};

export default SupplierCard;