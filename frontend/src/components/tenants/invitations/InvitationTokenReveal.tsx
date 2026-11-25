import { useCallback, useState } from "react";
import { LuCheck, LuCopy } from "react-icons/lu";

type InvitationTokenRevealProps = {
    token: string;
    email?: string;
    onCopied?: () => void;
};

export const InvitationTokenReveal = ({ token, email, onCopied }: InvitationTokenRevealProps) => {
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
                {email ? `Share this one-time token with ${email}.` : "Share this one-time token with the invitee."} It will not be shown again.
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