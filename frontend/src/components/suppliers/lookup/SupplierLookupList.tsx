// frontend/src/components/suppliers/lookup/SupplierLookupList.tsx

import type { SupplierLookupItem } from "@/types/suppliers";
import { SupplierAvatar, SupplierStatusBadge } from "../common";

interface SupplierLookupListProps {
    items: SupplierLookupItem[];
    onSelect: (item: SupplierLookupItem) => void;
    selectedId?: number;
}

const SupplierLookupList = ({ items, onSelect, selectedId }: SupplierLookupListProps) => {
    if (items.length === 0) {
        return (
            <div className="sup-lookup-empty">
                No suppliers found matching your search.
            </div>
        );
    }

    return (
        <ul className="sup-lookup-list">
            {items.map((item) => (
                <li
                    key={item.id}
                    className={`sup-lookup-item ${selectedId === item.id ? "sup-lookup-item--selected" : ""}`}
                    onClick={() => onSelect(item)}
                >
                    <SupplierAvatar name={item.name} size="sm" />
                    <div className="sup-lookup-item__content">
                        <span className="sup-lookup-item__name">{item.name}</span>
                        <span className="sup-lookup-item__code">{item.code}</span>
                    </div>
                    <SupplierStatusBadge status={item.status} />
                </li>
            ))}
        </ul>
    );
};

export default SupplierLookupList;