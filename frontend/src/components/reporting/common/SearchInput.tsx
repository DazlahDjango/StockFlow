// frontend/src/components/reporting/common/SearchInput.tsx

import { LuSearch, LuX } from "react-icons/lu";

export interface SearchInputProps {
    value: string;
    onChange: (value: string) => void;
    placeholder?: string;
    className?: string;
}

const SearchInput = ({ value, onChange, placeholder = "Search…", className = "" }: SearchInputProps) => (
    <div className={`rpt-search-input ${className}`.trim()}>
        <LuSearch size={14} className="rpt-search-input__icon" />
        <input
            type="search"
            className="rpt-search-input__field"
            value={value}
            onChange={(e) => onChange(e.target.value)}
            placeholder={placeholder}
            aria-label={placeholder}
        />
        {value.length > 0 && (
            <button type="button" className="rpt-search-input__clear" onClick={() => onChange("")} aria-label="Clear search">
                <LuX size={14} />
            </button>
        )}
    </div>
);

export default SearchInput;