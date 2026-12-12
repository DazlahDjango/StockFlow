// frontend/src/components/suppliers/common/SupplierTagChips.tsx

interface SupplierTagChipsProps {
    tags: string[];
    maxVisible?: number;
}

const SupplierTagChips = ({ tags, maxVisible = 3 }: SupplierTagChipsProps) => {
    if (!tags || tags.length === 0) return null;

    const visibleTags = tags.slice(0, maxVisible);
    const hiddenCount = tags.length - maxVisible;

    return (
        <div className="sup-chips">
            {visibleTags.map((tag, idx) => (
                <span key={idx} className="sup-chip">
                    {tag}
                </span>
            ))}
            {hiddenCount > 0 && (
                <span className="sup-chip sup-chip--more" title={tags.join(", ")}>
                    +{hiddenCount}
                </span>
            )}
        </div>
    );
};

export default SupplierTagChips;