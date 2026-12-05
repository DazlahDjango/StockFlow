// frontend/src/components/catalog/common/SkuDisplay.tsx

import { useState } from "react";
import { Copy, Check } from "lucide-react";

export interface SkuDisplayProps {
    sku: string | null | undefined;
    className?: string;
}

export const SkuDisplay = ({ sku, className = "" }: SkuDisplayProps) => {
    const [copied, setCopied] = useState(false);

    if (!sku) return <span className="cat-text-muted">—</span>;

    const handleCopy = (e: React.MouseEvent) => {
        e.stopPropagation();
        e.preventDefault();
        navigator.clipboard.writeText(sku);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    return (
        <span className={`cat-sku-display ${className}`.trim()}>
            <code className="cat-sku-code">{sku}</code>
            <button
                className="cat-sku-copy-btn"
                onClick={handleCopy}
                title="Copy SKU"
                type="button"
            >
                {copied ? <Check size={12} className="cat-text-success" /> : <Copy size={12} />}
            </button>
        </span>
    );
};

export default SkuDisplay;