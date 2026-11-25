import { useCallback, useEffect, useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { LuX } from "react-icons/lu";
import { useDomains, usePermission, useTenant } from "@/hooks/tenants";
import type { CreateDomainDto, TenantDomain } from "@/types/tenants";
import { DomainVerificationToken } from "./DomainVerificationToken";

type AddDomainDialogProps = {
    open: boolean;
    onClose: () => void;
};

export const AddDomainDialog = ({ open, onClose }: AddDomainDialogProps) => {
    const { data: tenantData } = useTenant();
    const { actions } = useDomains();
    const { can } = usePermission();
    const [hostname, setHostname] = useState("");
    const [isPrimary, setIsPrimary] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);
    const [created, setCreated] = useState<TenantDomain | null>(null);
    const slug = tenantData.current?.slug ?? "";
    const canManage = can("domain.manage");

    useEffect(() => {
        if (!open) return;
        setHostname("");
        setIsPrimary(false);
        setError(null);
        setCreated(null);
        setSubmitting(false);
    }, [open]);

    const onChangeHostname = useCallback((event: ChangeEvent<HTMLInputElement>) => { setHostname(event.target.value); setError(null); }, []);
    const onChangePrimary = useCallback((event: ChangeEvent<HTMLInputElement>) => setIsPrimary(event.target.checked), []);

    const submit = useCallback(async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        if (!slug) return;
        const trimmed = hostname.trim().toLowerCase().replace(/\.$/, "");
        if (!/^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+$/.test(trimmed)) { setError("Enter a valid hostname, for example app.example.com"); return; }
        setSubmitting(true);
        setError(null);
        try {
            const payload: CreateDomainDto = { hostname: trimmed, is_primary: isPrimary };
            const domain = await actions.create(slug, payload);
            setCreated(domain);
        } catch {
            setError("Could not add this domain. It may already be in use.");
        } finally {
            setSubmitting(false);
        }
    }, [actions, hostname, isPrimary, slug]);

    const close = useCallback(() => { if (!submitting) onClose(); }, [submitting, onClose]);

    if (!open) return null;

    return (
        <div className="sf-dialog__backdrop" role="presentation" onClick={(event) => { if (event.target === event.currentTarget) close(); }}>
            <div className="sf-dialog" role="dialog" aria-modal="true" aria-labelledby="sf-add-domain-title">
                <div className="sf-dialog__header">
                    <h2 id="sf-add-domain-title" className="sf-dialog__title">Add domain</h2>
                    <button type="button" className="sf-icon-button" onClick={close} aria-label="Close dialog" disabled={submitting}>
                        <LuX size={18} />
                    </button>
                </div>
                {created === null ? (
                    <form className="sf-dialog__body" onSubmit={submit} noValidate>
                        <label className="sf-field">
                            <span className="sf-field__label">Hostname</span>
                            <input className="sf-input" value={hostname} onChange={onChangeHostname} placeholder="app.example.com" disabled={submitting} />
                        </label>
                        <label className="sf-field sf-field--inline">
                            <input type="checkbox" checked={isPrimary} onChange={onChangePrimary} disabled={submitting} />
                            <span>Set as primary domain</span>
                        </label>
                        {error ? <p className="sf-field__error">{error}</p> : null}
                        <div className="sf-dialog__footer">
                            <button type="button" className="sf-button sf-button--secondary" onClick={close} disabled={submitting}>Cancel</button>
                            <button type="submit" className="sf-button sf-button--primary" disabled={submitting || !canManage}>{submitting ? "Adding..." : "Add domain"}</button>
                        </div>
                    </form>
                ) : (
                    <div className="sf-dialog__body">
                        {created.verification_token ? <DomainVerificationToken token={created.verification_token} hostname={created.hostname} /> : <p className="sf-dialog__hint">Domain added. A verification token was not returned by the server.</p>}
                        <div className="sf-dialog__footer">
                            <button type="button" className="sf-button sf-button--primary" onClick={close}>Done</button>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};