import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { LuX } from "react-icons/lu";
import { useDomains, useTenant } from "@/hooks/tenants";
import type { TenantDomain, VerifyDomainDto } from "@/types/tenants";
import { StatusBadge } from "../common/StatusBadge";

type VerifyDomainDialogProps = {
    open: boolean;
    domain: TenantDomain | null;
    onClose: () => void;
};

export const VerifyDomainDialog = ({ open, domain, onClose }: VerifyDomainDialogProps) => {
    const { data: tenantData } = useTenant();
    const { actions } = useDomains();
    const [token, setToken] = useState("");
    const [error, setError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);
    const slug = tenantData.current?.slug ?? "";

    useEffect(() => {
        if (!open) return;
        setToken("");
        setError(null);
        setSubmitting(false);
    }, [open]);

    const onChangeToken = useCallback((event: React.ChangeEvent<HTMLInputElement>) => { setToken(event.target.value); setError(null); }, []);

    const submit = useCallback(async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        if (!slug || !domain) return;
        const trimmed = token.trim();
        if (trimmed.length < 8) { setError("Verification token is too short"); return; }
        setSubmitting(true);
        setError(null);
        try {
            const payload: VerifyDomainDto = { token: trimmed };
            await actions.verify(slug, domain.id, payload);
            onClose();
        } catch {
            setError("Verification failed. Check that the TXT record matches and DNS has propagated.");
        } finally {
            setSubmitting(false);
        }
    }, [actions, domain, onClose, slug, token]);

    const close = useCallback(() => { if (!submitting) onClose(); }, [submitting, onClose]);

    if (!open || !domain) return null;

    return (
        <div className="sf-dialog__backdrop" role="presentation" onClick={(event) => { if (event.target === event.currentTarget) close(); }}>
            <form className="sf-dialog" role="dialog" aria-modal="true" aria-labelledby="sf-verify-title" onSubmit={submit} noValidate>
                <div className="sf-dialog__header">
                    <h2 id="sf-verify-title" className="sf-dialog__title">Verify {domain.hostname}</h2>
                    <button type="button" className="sf-icon-button" onClick={close} aria-label="Close dialog" disabled={submitting}>
                        <LuX size={18} />
                    </button>
                </div>
                <div className="sf-dialog__body">
                    <div className="sf-dialog__meta">
                        <span>Status</span>
                        <StatusBadge status={domain.status} />
                    </div>
                    <p className="sf-dialog__hint">Enter the verification token generated when this domain was added. The backend will confirm the DNS record.</p>
                    <label className="sf-field">
                        <span className="sf-field__label">Verification token</span>
                        <input className="sf-input" value={token} onChange={onChangeToken} disabled={submitting} />
                    </label>
                    {error ? <p className="sf-field__error">{error}</p> : null}
                </div>
                <div className="sf-dialog__footer">
                    <button type="button" className="sf-button sf-button--secondary" onClick={close} disabled={submitting}>Cancel</button>
                    <button type="submit" className="sf-button sf-button--primary" disabled={submitting || token.trim().length < 8}>{submitting ? "Verifying..." : "Verify domain"}</button>
                </div>
            </form>
        </div>
    );
};