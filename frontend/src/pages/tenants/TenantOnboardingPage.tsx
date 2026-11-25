import { useCallback, useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { PageHeader } from "@/components/tenants/common/PageHeader";
import { useTenant } from "@/hooks/tenants";
import type { CreateTenantDto } from "@/types/tenants";

type FormState = {
    name: string;
    slug: string;
    contact_email: string;
    currency: string;
    timezone: string;
};

type FormErrors = Partial<Record<keyof FormState, string>>;

const EMPTY_FORM: FormState = { name: "", slug: "", contact_email: "", currency: "", timezone: "" };

const slugify = (value: string): string => value.trim().toLowerCase().replace(/[^a-z0-9-]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 63);

const validate = (form: FormState): FormErrors => {
    const errors: FormErrors = {};
    if (!form.name.trim()) errors.name = "Workspace name is required";
    if (!/^[a-z0-9][a-z0-9-]{0,62}$/.test(form.slug)) errors.slug = "Use lowercase letters, numbers, and hyphens; must start with a letter or number";
    if (form.contact_email.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.contact_email.trim())) errors.contact_email = "Enter a valid email address";
    return errors;
};

export const TenantOnboardingPage = () => {
    const navigate = useNavigate();
    const { actions } = useTenant();
    const [form, setForm] = useState<FormState>(EMPTY_FORM);
    const [errors, setErrors] = useState<FormErrors>({});
    const [submitting, setSubmitting] = useState(false);

    const onChange = useCallback((event: ChangeEvent<HTMLInputElement>) => {
        const { name, value } = event.target;
        setForm((current) => {
            if (name === "slug") return { ...current, slug: slugify(value) };
            if (name === "name" && current.slug.length === 0) return { ...current, name: value, slug: slugify(value) };
            return { ...current, [name]: value };
        });
        setErrors((current) => ({ ...current, [name]: undefined }));
    }, []);

    const onSubmit = useCallback(async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const nextErrors = validate(form);
        if (Object.keys(nextErrors).length > 0) { setErrors(nextErrors); return; }
        setSubmitting(true);
        try {
            const payload: CreateTenantDto = {
                name: form.name.trim(),
                slug: form.slug.trim(),
                contact_email: form.contact_email.trim(),
                currency: form.currency.trim().toUpperCase(),
                timezone: form.timezone.trim(),
            };
            const tenant = await actions.create(payload);
            navigate(`/t/${tenant.slug}/dashboard`, { replace: true });
        } catch {
            setErrors({ slug: "Could not create this workspace. The slug may already be taken." });
        } finally {
            setSubmitting(false);
        }
    }, [actions, form, navigate]);

    return (
        <>
            <PageHeader title="Create workspace" description="Set up a new workspace. You will be its owner." />
            <section className="sf-panel sf-panel--narrow">
                <form className="sf-form" onSubmit={onSubmit} noValidate>
                    <div className="sf-form__grid">
                        <label className="sf-field">
                            <span className="sf-field__label">Workspace name</span>
                            <input className="sf-input" name="name" value={form.name} onChange={onChange} disabled={submitting} />
                            {errors.name ? <span className="sf-field__error">{errors.name}</span> : null}
                        </label>
                        <label className="sf-field">
                            <span className="sf-field__label">Slug</span>
                            <input className="sf-input" name="slug" value={form.slug} onChange={onChange} disabled={submitting} maxLength={63} />
                            {errors.slug ? <span className="sf-field__error">{errors.slug}</span> : null}
                        </label>
                        <label className="sf-field sf-field--full">
                            <span className="sf-field__label">Contact email</span>
                            <input className="sf-input" name="contact_email" type="email" value={form.contact_email} onChange={onChange} disabled={submitting} />
                            {errors.contact_email ? <span className="sf-field__error">{errors.contact_email}</span> : null}
                        </label>
                        <label className="sf-field">
                            <span className="sf-field__label">Currency</span>
                            <input className="sf-input" name="currency" value={form.currency} onChange={onChange} disabled={submitting} maxLength={3} placeholder="USD" />
                        </label>
                        <label className="sf-field">
                            <span className="sf-field__label">Timezone</span>
                            <input className="sf-input" name="timezone" value={form.timezone} onChange={onChange} disabled={submitting} placeholder="UTC" />
                        </label>
                    </div>
                    <div className="sf-form__actions">
                        <button type="submit" className="sf-button sf-button--primary" disabled={submitting}>{submitting ? "Creating..." : "Create workspace"}</button>
                        <button type="button" className="sf-button sf-button--secondary" onClick={() => navigate("/select-tenant")} disabled={submitting}>Cancel</button>
                    </div>
                </form>
            </section>
        </>
    );
};