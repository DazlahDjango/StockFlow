// frontend/src/components/suppliers/lookup/SupplierLookupPicker.tsx

import { useState, useRef, useEffect } from "react";
import { LuChevronDown, LuX } from "react-icons/lu";
import type { SupplierLookupItem } from "@/types/suppliers";
import SupplierLookupSearch from "./SupplierLookupSearch";
import { SupplierAvatar } from "../common";

interface SupplierLookupPickerProps {
    tenantSlug: string;
    value?: SupplierLookupItem | null;
    onChange: (item: SupplierLookupItem | null) => void;
    placeholder?: string;
    disabled?: boolean;
}

const SupplierLookupPicker = ({ tenantSlug, value, onChange, placeholder = "Select a supplier...", disabled }: SupplierLookupPickerProps) => {
    const [isOpen, setIsOpen] = useState(false);
    const wrapperRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (wrapperRef.current && !wrapperRef.current.contains(event.target as Node)) {
                setIsOpen(false);
            }
        };
        window.document.addEventListener("mousedown", handleClickOutside);
        return () => window.document.removeEventListener("mousedown", handleClickOutside);
    }, []);

    const handleSelect = (item: SupplierLookupItem) => {
        onChange(item);
        setIsOpen(false);
    };

    const handleClear = (e: React.MouseEvent) => {
        e.stopPropagation();
        onChange(null);
    };

    return (
        <div className="sup-lookup-picker" ref={wrapperRef}>
            <button
                type="button"
                className={`sup-input sup-lookup-trigger ${isOpen ? "sup-lookup-trigger--open" : ""}`}
                onClick={() => !disabled && setIsOpen(!isOpen)}
                disabled={disabled}
            >
                {value ? (
                    <div className="sup-flex-align-center sup-gap-2">
                        <SupplierAvatar name={value.name} size="sm" />
                        <div className="sup-flex-column">
                            <span className="sup-lookup-value">{value.name}</span>
                            <span className="sup-text-xs sup-text-muted">{value.code}</span>
                        </div>
                    </div>
                ) : (
                    <span className="sup-text-muted">{placeholder}</span>
                )}

                <div className="sup-lookup-actions">
                    {value && !disabled && (
                        <span className="sup-icon-btn sup-icon-btn--xs" onClick={handleClear}>
                            <LuX size={14} />
                        </span>
                    )}
                    <LuChevronDown size={16} className="sup-text-muted" />
                </div>
            </button>

            {isOpen && (
                <div className="sup-lookup-dropdown">
                    <SupplierLookupSearch
                        tenantSlug={tenantSlug}
                        onSelect={handleSelect}
                        selectedId={value?.id}
                    />
                </div>
            )}
        </div>
    );
};

export default SupplierLookupPicker;