// frontend/src/components/suppliers/suppliers/SupplierOverviewTab.tsx

import type { Supplier } from "@/types/suppliers";
import { SupplierTagChips, SupplierCapabilityChips } from "../common";
import { formatSupplierDate, supplierTypeLabel, supplierPaymentTermLabel } from "@/utils/suppliers";
import { LuMail, LuPhone, LuGlobe, LuMapPin, LuCreditCard, LuHash } from "react-icons/lu";

interface SupplierOverviewTabProps {
    supplier: Supplier;
}

const SupplierOverviewTab = ({ supplier }: SupplierOverviewTabProps) => {
    return (
        <div className="sup-overview">
            <div className="sup-overview__grid">
                <div className="sup-panel">
                    <h3 className="sup-panel__title">Contact Information</h3>
                    <ul className="sup-list-group">
                        <li className="sup-list-item">
                            <LuMail size={16} className="sup-text-muted" />
                            <span>{supplier.email || "N/A"}</span>
                        </li>
                        <li className="sup-list-item">
                            <LuPhone size={16} className="sup-text-muted" />
                            <span>{supplier.phone || "N/A"}</span>
                        </li>
                        <li className="sup-list-item">
                            <LuGlobe size={16} className="sup-text-muted" />
                            <span>{supplier.website || "N/A"}</span>
                        </li>
                    </ul>
                </div>

                <div className="sup-panel">
                    <h3 className="sup-panel__title">Business Details</h3>
                    <ul className="sup-list-group">
                        <li className="sup-list-item">
                            <LuMapPin size={16} className="sup-text-muted" />
                            <span>{supplier.country} ({supplier.currency})</span>
                        </li>
                        <li className="sup-list-item">
                            <LuHash size={16} className="sup-text-muted" />
                            <span>Tax ID: {supplier.tax_id || "N/A"}</span>
                        </li>
                        <li className="sup-list-item">
                            <LuCreditCard size={16} className="sup-text-muted" />
                            <span>{supplierTypeLabel(supplier.type)} - {supplierPaymentTermLabel(supplier.payment_term)}</span>
                        </li>
                    </ul>
                </div>
            </div>

            <div className="sup-panel">
                <h3 className="sup-panel__title">System Metadata</h3>
                <div className="sup-overview__meta">
                    <span>Created: {formatSupplierDate(supplier.created_at)}</span>
                    <span>Last Updated: {formatSupplierDate(supplier.updated_at)}</span>
                </div>
            </div>

            {(supplier.tags.length > 0 || supplier.capabilities.length > 0) && (
                <div className="sup-panel">
                    <h3 className="sup-panel__title">Tags & Capabilities</h3>
                    <div className="sup-overview__tags">
                        <SupplierTagChips tags={supplier.tags} maxVisible={10} />
                        <SupplierCapabilityChips capabilities={supplier.capabilities} maxVisible={10} />
                    </div>
                </div>
            )}
        </div>
    );
};

export default SupplierOverviewTab;