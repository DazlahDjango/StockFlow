// frontend/src/components/catalog/categories/CategoryBreadcrumb.tsx

import { Fragment } from "react";
import type { Category } from "@/types/catalog";
import { ChevronRight } from "lucide-react";

export interface CategoryBreadcrumbProps {
    path: Category[];
    onNavigate: (id: string) => void;
}

export const CategoryBreadcrumb = ({ path, onNavigate }: CategoryBreadcrumbProps) => {
    if (!path || path.length === 0) return null;

    return (
        <nav className="cat-breadcrumb" aria-label="Breadcrumb">
            <ol className="cat-breadcrumb-list">
                <li className="cat-breadcrumb-item">
                    <button onClick={() => onNavigate("")} className="cat-breadcrumb-link">All Categories</button>
                </li>
                {path.map((category, index) => {
                    const isLast = index === path.length - 1;
                    return (
                        <Fragment key={category.id}>
                            <li className="cat-breadcrumb-separator"><ChevronRight size={14} /></li>
                            <li className="cat-breadcrumb-item">
                                {isLast ? (
                                    <span className="cat-breadcrumb-current">{category.name}</span>
                                ) : (
                                    <button onClick={() => onNavigate(category.id)} className="cat-breadcrumb-link">
                                        {category.name}
                                    </button>
                                )}
                            </li>
                        </Fragment>
                    );
                })}
            </ol>
        </nav>
    );
};

export default CategoryBreadcrumb;