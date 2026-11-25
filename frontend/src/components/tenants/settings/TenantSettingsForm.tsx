import { useCallback, useEffect, useMemo, useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { LuCheck } from "react-icons/lu";
import { usePermission, useTenant, useTenantSettings } from "@/hooks/tenants";
import type { UpdateSettingsDto } from "@/types/tenants";
import { RequirePermission } from "../common/RequirePermission";

type FormState = {
    allow_negative_stock: boolean;
    require_po_approval: boolean;
    require_stock_adjustment_reason: boolean;
    default_warehouse_code: string;
    po_approval_threshold: string;
    timezone: string;
    currency: string;
    locale: string;
};

type FormErrors = Partial<Record<keyof FormState, string>>;

const EMPTY_FORM: FormState = { allow_negative_stock: false, require_po_approval: false, require_stock_adjustment_reason: false, default_warehouse_code: "", po_approval_threshold: "", timezone: "", currency: "", locale: "" };

const toForm = (source: { allow_negative_stock: boolean; require_po_approval: boolean; require_stock_adjustment_reason: boolean; default_warehouse_code: string | null; po_approval_threshold: string | null; timezone: string | null; currency: string | null; locale: string | null }): FormState => ({
    allow_negative_stock: source.allow_negative_stock,
    require_po_approval: source.require_po_approval,
    require_stock_adjustment_reason: source.require_stock_adjustment_reason,
    default_warehouse_code: source.default_warehouse_code ?? "",
    po_approval_threshold: source.po_approval_threshold ?? "",
    timezone: source.timezone ?? "",
    currency: source.currency ?? "",
    locale: source.locale ?? "",
});

const toPayload = (form: FormState): UpdateSettingsDto => {
    const payload: UpdateSettingsDto = {};
    payload.allow_negative_stock = form.allow_negative_stock;
    payload.require_po_approval = form.require_po_approval;
    payload.require_stock_adjustment_reason = form.require_stock_adjustment_reason;
    payload.default_warehouse_code = form.default_warehouse_code.trim();
    payload.timezone = form.timezone.trim();
    payload.currency = form.currency.trim().toUpperCase();
    payload.locale = form.locale.trim();
    if (form.po_approval_threshold.trim().length === 0) payload.po_approval_threshold = null;
    else payload.po_approval_threshold = form.po_approval_threshold.trim();
    return payload;
};

const validate = (form: FormState): FormErrors => {
    const errors: FormErrors = {};
    if (form.po_approval_threshold.trim().length > 0 && Number.isNaN(Number(form.po_approval_threshold))) errors.po_approval_threshold = "Enter a number or leave empty";
    if (form.po_approval_threshold.trim().length > 0 && Number(form.po_approval_threshold) < 0) errors.po_approval_threshold = "Threshold cannot be negative";
    return errors;
};

export const TenantSettingsForm = () => {
    const { data: tenantData } = useTenant();
    const { data, actions, status, isLoading } = useTenantSettings();
    const { can } = usePermission();
    const slug = tenantData.current?.slug ?? "";
    const [form, setForm] = useState<FormState>(EMPTY_FORM);
    const [errors, setErrors] = useState<FormErrors>({});
    const [submitting, setSubmitting] = useState(false);
    const [saved, setSaved] = useState(false);
    const canManage = can("settings.manage");

    useEffect(() => {
        if (!slug) return;
        if (status === "idle") actions.load(slug).catch(() => undefined);
    }, [slug, status, actions]);

    useEffect(() => {
        if (data.settings) setForm(toForm(data.settings));
    }, [data.settings]);

    const onChange = useCallback((event: ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
        const target = event.target;
        const name = target.name as keyof FormState;
        if (target instanceof HTMLInputElement && target.type === "checkbox") {
            setForm((current) => ({ ...current, [name]: target.checked }));
        } else {
            setForm((current) => ({ ...current, [name]: target.value }));
        }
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
            setErrors({ currency: "Could not save settings. Try again." });
        } finally {
            setSubmitting(false);
        }
    }, [actions, form, slug]);

    const disabled = submitting || isLoading || !canManage;
    const currencyValue = useMemo(() => data.currency ?? form.currency, [data.currency, form.currency]);

    return (
        <form className="sf-form" onSubmit={onSubmit} noValidate>
            <fieldset className="sf-form__fieldset" disabled={disabled}>
                <legend className="sf-form__legend">Stock rules</legend>
                <label className="sf-field sf-field--inline">
                    <input type="checkbox" name="allow_negative_stock" checked={form.allow_negative_stock} onChange={onChange} />
                    <span>Allow negative stock</span>
                </label>
                <label className="sf-field sf-field--inline">
                    <input type="checkbox" name="require_po_approval" checked={form.require_po_approval} onChange={onChange} />
                    <span>Require purchase order approval</span>
                </label>
                <label className="sf-field sf-field--inline">
                    <input type="checkbox" name="require_stock_adjustment_reason" checked={form.require_stock_adjustment_reason} onChange={onChange} />
                    <span>Require reason for stock adjustments</span>
                </label>
                <label className="sf-field">
                    <span className="sf-field__label">PO approval threshold</span>
                    <input className="sf-input" name="po_approval_threshold" value={form.po_approval_threshold} onChange={onChange} placeholder="0.00" />
                    {errors.po_approval_threshold ? <span className="sf-field__error">{errors.po_approval_threshold}</span> : null}
                </label>
            </fieldset>
            <fieldset className="sf-form__fieldset" disabled={disabled}>
                <legend className="sf-form__legend">Defaults</legend>
                <label className="sf-field">
                    <span className="sf-field__label">Default warehouse code</span>
                    <input className="sf-input" name="default_warehouse_code" value={form.default_warehouse_code} onChange={onChange} maxLength={32} />
                </label>
                <label className="sf-field">
                    <span className="sf-field__label">Currency</span>
                    <input className="sf-input" name="currency" value={currencyValue} onChange={onChange} maxLength={3} />
                    {errors.currency ? <span className="sf-field__error">{errors.currency}</span> : null}
                </label>
                <label className="sf-field">
                    <span className="sf-field__label">Timezone</span>
                    <input className="sf-input" name="timezone" value={form.timezone} onChange={onChange} placeholder="UTC" />
                </label>
                <label className="sf-field">
                    <span className="sf-field__label">Locale</span>
                    <input className="sf-input" name="locale" value={form.locale} onChange={onChange} maxLength={16} />
                </label>
            </fieldset>
            <RequirePermission permission="settings.manage">
                <div className="sf-form__actions">
                    <button type="submit" className="sf-button sf-button--primary" disabled={disabled}>{submitting ? "Saving..." : "Save settings"}</button>
                    {saved ? <span className="sf-form__saved"><LuCheck size={16} aria-hidden="true" /> Saved</span> : null}
                </div>
            </RequirePermission>
            {!canManage ? <p className="sf-panel__meta">You do not have permission to change settings.</p> : null}
        </form>
    );
};