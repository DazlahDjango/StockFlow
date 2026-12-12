// frontend/src/utils/suppliers/mask.util.ts

export function maskAccountNumber(value: string, visible = 4): string {
    if (!value) return "";
    const text = String(value);
    if (text.length <= visible) return "*".repeat(text.length);
    return "*".repeat(text.length - visible) + text.slice(-visible);
}

export function maskIban(value: string, visible = 6): string {
    if (!value) return "";
    const text = String(value).replace(/\s+/g, "");
    if (text.length <= visible) return "*".repeat(text.length);
    return "*".repeat(text.length - visible) + text.slice(-visible);
}

export function maskSwift(value: string, visible = 2): string {
    if (!value) return "";
    const text = String(value);
    if (text.length <= visible) return "*".repeat(text.length);
    return text.slice(0, 2) + "*".repeat(Math.max(text.length - visible - 2, 0)) + text.slice(-visible);
}

export function maskRouting(value: string, visible = 4): string {
    if (!value) return "";
    const text = String(value);
    if (text.length <= visible) return "*".repeat(text.length);
    return "*".repeat(text.length - visible) + text.slice(-visible);
}

export function maskBankField(field: "account_number" | "iban" | "swift" | "routing", value: string): string {
    if (field === "iban") return maskIban(value);
    if (field === "swift") return maskSwift(value);
    if (field === "routing") return maskRouting(value);
    return maskAccountNumber(value);
}

export function maskEmail(value: string, visible = 2): string {
    if (!value) return "";
    const parts = value.split("@");
    const local = parts[0] ?? "";
    const domain = parts[1] ?? "";
    if (!domain) return value;
    if (local.length <= visible) return `${"*".repeat(local.length)}@${domain}`;
    return `${local.slice(0, visible)}${"*".repeat(local.length - visible)}@${domain}`;
}

export function maskPhone(value: string, visible = 3): string {
    if (!value) return "";
    const text = String(value);
    if (text.length <= visible) return "*".repeat(text.length);
    return "*".repeat(text.length - visible) + text.slice(-visible);
}