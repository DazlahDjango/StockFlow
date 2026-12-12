// frontend/src/components/suppliers/categories/CategorySupplierCountBadge.tsx

interface CategorySupplierCountBadgeProps {
    count: number;
}

const CategorySupplierCountBadge = ({ count }: CategorySupplierCountBadgeProps) => {
    if (count <= 0) return null;

    return (
        <span className="sup-badge sup-badge--type sup-badge--count">
            {count} {count === 1 ? "supplier" : "suppliers"}
        </span>
    );
};

export default CategorySupplierCountBadge;