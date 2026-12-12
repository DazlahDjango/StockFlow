// frontend/src/components/suppliers/common/SupplierCapabilityChips.tsx

interface SupplierCapabilityChipsProps {
    capabilities: string[];
    maxVisible?: number;
}

const SupplierCapabilityChips = ({ capabilities, maxVisible = 3 }: SupplierCapabilityChipsProps) => {
    if (!capabilities || capabilities.length === 0) return null;

    const visibleCaps = capabilities.slice(0, maxVisible);
    const hiddenCount = capabilities.length - maxVisible;

    return (
        <div className="sup-chips">
            {visibleCaps.map((cap, idx) => (
                <span key={idx} className="sup-chip sup-chip--capability">
                    {cap.replace("_", " ")}
                </span>
            ))}
            {hiddenCount > 0 && (
                <span className="sup-chip sup-chip--more" title={capabilities.join(", ")}>
                    +{hiddenCount}
                </span>
            )}
        </div>
    );
};

export default SupplierCapabilityChips;