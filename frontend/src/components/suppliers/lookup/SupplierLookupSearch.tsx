// frontend/src/components/suppliers/lookup/SupplierLookupSearch.tsx

import { useState, useEffect } from "react";
import { LuSearch, LuLoader } from "react-icons/lu";
import { useSupplierLookup } from "@/hooks/suppliers";
import SupplierLookupList from "./SupplierLookupList";
import type { SupplierLookupItem } from "@/types/suppliers";

interface SupplierLookupSearchProps {
    tenantSlug: string;
    onSelect: (item: SupplierLookupItem) => void;
    selectedId?: number;
}

const SupplierLookupSearch = ({ tenantSlug, onSelect, selectedId }: SupplierLookupSearchProps) => {
    const [term, setTerm] = useState("");
    const { searchResults, loading, search } = useSupplierLookup(tenantSlug);

    useEffect(() => {
        const delayDebounceFn = setTimeout(() => {
            if (term.length >= 2) {
                search(term);
            }
        }, 300);

        return () => clearTimeout(delayDebounceFn);
    }, [term, search]);

    return (
        <div className="sup-lookup-search">
            <div className="sup-input-group sup-mb-2">
                <LuSearch className="sup-input-icon" size={16} />
                <input
                    type="text"
                    className="sup-input"
                    placeholder="Search by supplier name or code..."
                    value={term}
                    onChange={(e) => setTerm(e.target.value)}
                    autoFocus
                />
                {loading && <LuLoader className="sup-input-end-icon sup-spin" size={16} />}
            </div>

            <div className="sup-lookup-results">
                {term.length < 2 ? (
                    <div className="sup-lookup-hint">Type at least 2 characters to search.</div>
                ) : (
                    <SupplierLookupList
                        items={searchResults}
                        onSelect={onSelect}
                        selectedId={selectedId}
                    />
                )}
            </div>
        </div>
    );
};

export default SupplierLookupSearch;