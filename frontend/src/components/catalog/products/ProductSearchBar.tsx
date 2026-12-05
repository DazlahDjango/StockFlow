// frontend/src/components/catalog/products/ProductSearchBar.tsx

import { Search } from "lucide-react";
import { useState } from "react";

export interface ProductSearchBarProps {
    onSearch: (query: string) => void;
}

export const ProductSearchBar = ({ onSearch }: ProductSearchBarProps) => {
    const [query, setQuery] = useState("");

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSearch(query);
    };

    return (
        <form className="cat-search-bar-compact" onSubmit={handleSubmit}>
            <Search size={16} className="cat-text-muted" />
            <input
                type="text"
                placeholder="Quick find..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
            />
        </form>
    );
};

export default ProductSearchBar;