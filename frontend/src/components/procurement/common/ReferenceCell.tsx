import { useState } from "react";
import { Check, Copy } from "lucide-react";

interface ReferenceCellProps {
    reference: string;
    className?: string;
    onCopied?: () => void;
}

export const ReferenceCell = ({ reference, className, onCopied }: ReferenceCellProps) => {
    const [copied, setCopied] = useState(false);

    const handleCopy = async () => {
        try {
            if (typeof navigator !== "undefined" && navigator.clipboard) {
                await navigator.clipboard.writeText(reference);
                setCopied(true);
                window.setTimeout(() => setCopied(false), 1500);
                onCopied?.();
            }
        } catch {
            // no-op
        }
    };

    return (
        <span className={`proc-reference-cell ${className ?? ""}`.trim()}>
            <code className="proc-reference-cell__code">{reference}</code>
            <button type="button" className="proc-reference-cell__copy" onClick={handleCopy} aria-label="Copy reference">
                {copied ? <Check size={14} /> : <Copy size={14} />}
            </button>
        </span>
    );
};

export default ReferenceCell;