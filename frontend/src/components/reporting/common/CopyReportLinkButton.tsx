// frontend/src/components/reporting/common/CopyReportLinkButton.tsx

import { useState } from "react";
import { LuLink, LuCheck } from "react-icons/lu";

export interface CopyReportLinkButtonProps {
    reportKey: string;
    params?: Record<string, unknown>;
    label?: string;
    className?: string;
}

const CopyReportLinkButton = ({ reportKey, params, label = "Copy link", className = "" }: CopyReportLinkButtonProps) => {
    const [copied, setCopied] = useState(false);

    const handleCopy = async () => {
        const query = new URLSearchParams();
        query.set("report_key", reportKey);
        if (params) {
            Object.entries(params).forEach(([key, value]) => {
                if (value === undefined || value === null) return;
                query.set(key, String(value));
            });
        }
        const url = `${window.location.origin}${window.location.pathname}?${query.toString()}`;
        try {
            await navigator.clipboard.writeText(url);
            setCopied(true);
            window.setTimeout(() => setCopied(false), 1500);
        } catch {
            return;
        }
    };

    return (
        <button type="button" className={`rpt-btn rpt-btn--ghost rpt-btn--sm ${className}`.trim()} onClick={handleCopy}>
            {copied ? <LuCheck size={14} /> : <LuLink size={14} />}
            <span>{copied ? "Copied" : label}</span>
        </button>
    );
};

export default CopyReportLinkButton;