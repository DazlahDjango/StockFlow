import { useCallback, useEffect, useMemo, useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { LuCheck } from "react-icons/lu";
import { useTenant, useTenantSettings } from "@/hooks/tenants";
import type { UpdateTenantDto } from "@/types/tenants";

type FormState = {
    name: string;
    legal_name: string;
    contact_email: string;
    contact_phone: string;
    country: string;
    currency: string;
    timezone: string;
};

type FormErrors = Partial<Record<keyof FormState, string>>;

const EMPTY_FORM: FormState = { name: "", legal_name: "", contact_email: "", contact_phone: "", country: "", currency: "", timezone: "" };

const toForm = (source: { name: string; legal_name: string | null; contact_email: string | null; contact_phone: string | null; country: string | null; currency: string | null; timezone: string | null }): FormState => ({
    name: source.name,
    legal_name: source.legal_name ?? "",
    contact_email: source.contact_email ?? "",
    contact_phone: source.contact_phone ?? "",
    country: source.country ?? "",
    currency: source.currency ?? "",
    timezone: source.timezone ?? "",
});

const toPayload = (form: FormState): UpdateTenantDto => ({
    name: form.name.trim(),
    legal_name: form.legal_name.trim(),
    contact_email: form.contact_email.trim(),
    contact_phone: form.contact_phone.trim(),
    country: form.country.trim().toUpperCase(),
    currency: form.currency.trim().toUpperCase(),
    timezone: form.timezone.trim(),
});

const validate = (form: FormState): FormErrors => {
    const errors: FormErrors = {};
    if (!form.name.trim()) errors.name = "Name is required";
    if (form.contact_email.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.contact_email.trim())) errors.contact_email = "Enter a valid email address";
    return errors;
};

export const TenantGeneralForm = () => {
    const { data: tenantData, actions, isLoading } = useTenant();
    const { data: settingsData } = useTenantSettings();
    const slug = tenantData.current?.slug ?? "";
    const [form, setForm] = useState<FormState>(EMPTY_FORM);
    const [errors, setErrors] = useState<FormErrors>({});
    const [submitting, setSubmitting] = useState(false);
    const [saved, setSaved] = useState(false);

    useEffect(() => {
        if (tenantData.current) setForm(toForm(tenantData.current));
    }, [tenantData.current]);

    const onChange = useCallback((event: ChangeEvent<HTMLInputElement>) => {
        const { name, value } = event.target;
        setForm((current) => ({ ...current, [name]: value }));
        setErrors((current) => ({ ...current, [name]: undefined }));
        setSaved(false);
    }, []);

    const onSubmit = useCallback(async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const nextErrors = validate(form);
        if (Object.keys(nextErrors).length > 0) { setErrors(nextErrors); return; }
        if (!slug) return;
        setSubmitting(true);
        try {
            await actions.update(slug, toPayload(form));
            setSaved(true);
        } catch {
            setErrors({ name: "Could not save changes. Try again." });
        } finally {
            setSubmitting(false);
        }
    }, [actions, form, slug]);

    const currencyHint = useMemo(() => settingsData.currency ?? form.currency, [settingsData.currency, form.currency]);

    return (
        <form className="sf-form" onSubmit={onSubmit} noValidate>
            <div className="sf-form__grid">
                <label className="sf-field">
                    <span className="sf-field__label">Name</span>
                    <input className="sf-input" name="name" value={form.name} onChange={onChange} disabled={submitting || isLoading} />
                    {errors.name ? <span className="sf-field__error">{errors.name}</span> : null}
                </label>
                <label className="sf-field">
                    <span className="sf-field__label">Legal name</span>
                    <input className="sf-input" name="legal_name" value={form.legal_name} onChange={onChange} disabled={submitting || isLoading} />
                </label>
                <label className="sf-field">
                    <span className="sf-field__label">Contact email</span>
                    <input className="sf-input" name="contact_email" type="email" value={form.contact_email} onChange={onChange} disabled={submitting || isLoading} />
                    {errors.contact_email ? <span className="sf-field__error">{errors.contact_email}</span> : null}
                </label>
                <label className="sf-field">
                    <span className="sf-field__label">Contact phone</span>
                    <input className="sf-input" name="contact_phone" value={form.contact_phone} onChange={onChange} disabled={submitting || isLoading} />
                </label>
                <label className="sf-field">
                    <span className="sf-field__label">Country</span>
                    <input className="sf-input" name="country" value={form.country} onChange={onChange} disabled={submitting || isLoading} maxLength={2} />
                </label>
                <label className="sf-field">
                    <span className="sf-field__label">Currency</span>
                    <input className="sf-input" name="currency" value={form.currency} onChange={onChange} disabled={submitting || isLoading} maxLength={3} placeholder={currencyHint ?? ""} />
                </label>
                <label className="sf-field sf-field--full">
                    <span className="sf-field__label">Timezone</span>
                    <input className="sf-input" name="timezone" value={form.timezone} onChange={onChange} disabled={submitting || isLoading} placeholder="UTC" />
                </label>
            </div>
            <div className="sf-form__actions">
                <button type="submit" className="sf-button sf-button--primary" disabled={submitting || isLoading}>{submitting ? "Saving..." : "Save changes"}</button>
                {saved ? <span className="sf-form__saved"><LuCheck size={16} aria-hidden="true" /> Saved</span> : null}
            </div>
        </form>
    );
};