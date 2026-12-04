import React, { useState } from "react";
import { LuCopy, LuCheck } from "react-icons/lu";

interface CopyButtonProps {
    text: string;
    label?: string;
}

export const CopyButton: React.FC<CopyButtonProps> = ({ text, label = "Copy" }) => {
    const [copied, setCopied] = useState(false);

    const handleCopy = async () => {
        await navigator.clipboard.writeText(text);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    return (
        <button
            onClick={handleCopy}
            className="inline-flex items-center gap-1.5 text-sm font-medium transition-colors"
            style={{ color: copied ? "var(--sf-success)" : "var(--sf-primary-hover)" }}
        >
            {copied ? <LuCheck size={16} /> : <LuCopy size={16} />}
            {copied ? "Copied!" : label}
        </button>
    );
};

export default CopyButton;