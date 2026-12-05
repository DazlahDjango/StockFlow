// frontend/src/components/catalog/categories/CategoryList.tsx

import type { Category } from "@/types/catalog";
import { CategoryCard } from "./CategoryCard";

export interface CategoryListProps {
    categories: Category[];
    onEdit: (category: Category) => void;
    onDelete: (category: Category) => void;
    onView: (category: Category) => void;
}

export const CategoryList = ({ categories, onEdit, onDelete, onView }: CategoryListProps) => {
    return (
        <div className="cat-grid-layout">
            {categories.map((category) => (
                <CategoryCard
                    key={category.id}
                    category={category}
                    onEdit={onEdit}
                    onDelete={onDelete}
                    onView={onView}
                />
            ))}
        </div>
    );
};

export default CategoryList;