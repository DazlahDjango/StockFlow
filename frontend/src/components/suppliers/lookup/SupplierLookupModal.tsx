// frontend/src/components/suppliers/lookup/SupplierLookupModal.tsx

import { useState } from "react";
import { LuX } from "react-icons/lu";
import type { SupplierLookupItem } from "@/types/suppliers";
import SupplierLookupSearch from "./SupplierLookupSearch";
import SupplierSummaryCard from "./SupplierSummaryCard";
import { useSupplierLookup } from "@/hooks/suppliers";

interface SupplierLookupModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSelect: (item: SupplierLookupItem) => void;
    tenantSlug: string;
}

const SupplierLookupModal = ({ isOpen, onClose, onSelect, tenantSlug }: SupplierLookupModalProps) => {
    const [selectedItem, setSelectedItem] = useState<SupplierLookupItem | null>(null);
    const { cachedSummaries, getSummary } = useSupplierLookup(tenantSlug);

    if (!isOpen) return null;

    const handleSelect = (item: SupplierLookupItem) => {
        setSelectedItem(item);
        getSummary(item.id);
    };

    const handleConfirm = () => {
        if (selectedItem) {
            onSelect(selectedItem);
            onClose();
        }
    };

    const summary = selectedItem ? cachedSummaries[selectedItem.id] : null;

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog sup-dialog--lookup">
                <div className="sup-dialog__header">
                    <h3 className="sup-dialog__title">Select Supplier</h3>
                    <button type="button" className="sup-icon-btn" onClick={onClose}>
                        <LuX size={20} />
                    </button>
                </div>

                <div className="sup-lookup-modal__body">
                    <div className="sup-lookup-modal__list-pane">
                        <SupplierLookupSearch
                            tenantSlug={tenantSlug}
                            onSelect={handleSelect}
                            selectedId={selectedItem?.id}
                        />
                    </div>

                    {selectedItem && (
                        <div className="sup-lookup-modal__detail-pane">
                            {summary ? (
                                <SupplierSummaryCard summary={summary} />
                            ) : (
                                <div className="sup-lookup-hint">Loading summary...</div>
                            )}
                        </div>
                    )}
                </div>

                <div className="sup-dialog__actions">
                    <button type="button" className="sup-btn sup-btn--secondary" onClick={onClose}>
                        Cancel
                    </button>
                    <button type="button" className="sup-btn sup-btn--primary" onClick={handleConfirm} disabled={!selectedItem}>
                        Select Supplier
                    </button>
                </div>
            </div>
        </div>
    );
};

export default SupplierLookupModal;