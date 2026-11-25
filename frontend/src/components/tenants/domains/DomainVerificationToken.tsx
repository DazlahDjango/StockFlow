import { useCallback, useState } from "react";
import { LuCheck, LuCopy } from "react-icons/lu";

type DomainVerificationTokenProps = {
    token: string;
    hostname?: string;
    onCopied?: () => void;
};

export const DomainVerificationToken = ({ token, hostname, onCopied }: DomainVerificationTokenProps) => {
    const [copied, setCopied] = useState(false);

    const copy = useCallback(() => {
        navigator.clipboard.writeText(token).then(() => {
            setCopied(true);
            if (onCopied) onCopied();
            window.setTimeout(() => setCopied(false), 2000);
        }).catch(() => undefined);
    }, [token, onCopied]);

    return (
        <div className="sf-token">
            <p className="sf-dialog__hint">
                Add this TXT record to {hostname ?? "your DNS provider"}, then verify the domain.
            </p>
            <div className="sf-token__row">
                <code className="sf-token__value">{token}</code>
                <button type="button" className="sf-button sf-button--secondary" onClick={copy}>
                    {copied ? <LuCheck size={16} aria-hidden="true" /> : <LuCopy size={16} aria-hidden="true" />}
                    <span>{copied ? "Copied" : "Copy"}</span>
                </button>
            </div>
        </div>
    );
};