// frontend/src/components/suppliers/common/SupplierCodeCopyButton.tsx

import { useState } from "react";
import { LuCopy, LuCheck } from "react-icons/lu";

interface SupplierCodeCopyButtonProps {
    code: string;
    className?: string;
}

const SupplierCodeCopyButton = ({ code, className = "" }: SupplierCodeCopyButtonProps) => {
    const [copied, setCopied] = useState(false);

    const handleCopy = () => {
        navigator.clipboard.writeText(code).then(() => {
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        });
    };

    return (
        <button
            type="button"
            className={`sup-code-copy ${className}`.trim()}
            onClick={handleCopy}
            title="Copy supplier code"
            aria-label={`Copy supplier code ${code}`}
        >
            <span>{code}</span>
            {copied ? <LuCheck size={14} className="sup-text-success" /> : <LuCopy size={14} className="sup-text-muted" />}
        </button>
    );
};

export default SupplierCodeCopyButton;