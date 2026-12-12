// frontend/src/services/suppliers/bankAccount.service.ts

import { BaseService, type RequestOptions } from "./base.service";
import { SUPPLIERS_API } from "@/constants/api/suppliers";
import type { SupplierBankAccount, SupplierBankAccountListItem, SupplierBankAccountSensitive, SupplierBankAccountCreatePayload, SupplierBankAccountUpdatePayload } from "@/types/suppliers";

export class BankAccountService extends BaseService {
    async list(tenantSlug: string, supplierId: number, options?: RequestOptions): Promise<SupplierBankAccountListItem[]> {
        return this.request<SupplierBankAccountListItem[]>({
            url: SUPPLIERS_API.bankAccount.list(tenantSlug, supplierId),
            method: "GET",
        }, options);
    }

    async get(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierBankAccount> {
        return this.request<SupplierBankAccount>({
            url: SUPPLIERS_API.bankAccount.detail(tenantSlug, supplierId, id),
            method: "GET",
        }, options);
    }

    async create(tenantSlug: string, supplierId: number, payload: SupplierBankAccountCreatePayload, options?: RequestOptions): Promise<SupplierBankAccount> {
        return this.request<SupplierBankAccount>({
            url: SUPPLIERS_API.bankAccount.create(tenantSlug, supplierId),
            method: "POST",
            data: payload,
        }, options);
    }

    async update(tenantSlug: string, supplierId: number, id: number, payload: SupplierBankAccountUpdatePayload, options?: RequestOptions): Promise<SupplierBankAccount> {
        return this.request<SupplierBankAccount>({
            url: SUPPLIERS_API.bankAccount.update(tenantSlug, supplierId, id),
            method: "PATCH",
            data: payload,
        }, options);
    }

    async delete(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<void> {
        return this.requestVoid({
            url: SUPPLIERS_API.bankAccount.delete(tenantSlug, supplierId, id),
            method: "DELETE",
        }, options);
    }

    async restore(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierBankAccount> {
        return this.request<SupplierBankAccount>({
            url: SUPPLIERS_API.bankAccount.restore(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async setPrimary(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierBankAccount> {
        return this.request<SupplierBankAccount>({
            url: SUPPLIERS_API.bankAccount.setPrimary(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async unsetPrimary(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierBankAccount> {
        return this.request<SupplierBankAccount>({
            url: SUPPLIERS_API.bankAccount.unsetPrimary(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async verify(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierBankAccount> {
        return this.request<SupplierBankAccount>({
            url: SUPPLIERS_API.bankAccount.verify(tenantSlug, supplierId, id),
            method: "POST",
        }, options);
    }

    async getSensitive(tenantSlug: string, supplierId: number, id: number, options?: RequestOptions): Promise<SupplierBankAccountSensitive> {
        return this.request<SupplierBankAccountSensitive>({
            url: SUPPLIERS_API.bankAccount.sensitive(tenantSlug, supplierId, id),
            method: "GET",
        }, options);
    }
}

export const bankAccountService = new BankAccountService();