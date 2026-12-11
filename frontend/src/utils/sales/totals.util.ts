// frontend/src/utils/sales/totals.util.ts

import { addMoney, clampMoneyNonNegative, multiplyMoney, parseMoney, subtractMoney } from "./currency.util";

export interface LineTotalInput {
    quantity: string | number;
    unit_price: string | number;
    discount_percent?: string | number;
    tax_rate?: string | number;
}

export interface LineTotals {
    subtotal: string;
    discount_amount: string;
    taxable: string;
    tax_amount: string;
    total_amount: string;
}

export const computeLineTotals = (input: LineTotalInput): LineTotals => {
    const quantity = typeof input.quantity === "number" ? input.quantity : Number.parseFloat(String(input.quantity)) || 0;
    const unitPrice = parseMoney(input.unit_price);
    const discountPercent = Number.parseFloat(String(input.discount_percent ?? 0)) || 0;
    const taxRate = Number.parseFloat(String(input.tax_rate ?? 0)) || 0;
    const subtotal = (quantity * unitPrice).toFixed(2);
    const discountAmount = discountPercent > 0 ? ((quantity * unitPrice) * (discountPercent / 100)).toFixed(2) : "0.00";
    const taxable = subtractMoney(subtotal, discountAmount);
    const taxAmount = taxRate > 0 ? (parseMoney(taxable) * (taxRate / 100)).toFixed(2) : "0.00";
    const totalAmount = addMoney(taxable, taxAmount);
    return { subtotal, discount_amount: discountAmount, taxable, tax_amount: taxAmount, total_amount: totalAmount };
};

export interface OrderTotalsInput {
    lines: LineTotals[];
    shipping_amount?: string | number;
    order_discount_percent?: string | number;
    order_discount_amount?: string | number;
}

export interface OrderTotals {
    subtotal: string;
    discount_amount: string;
    tax_amount: string;
    shipping_amount: string;
    total_amount: string;
    balance_due: string;
    total_ordered_quantity: string;
}

export const computeOrderTotals = (input: OrderTotalsInput, paidAmount: string | number = 0): OrderTotals => {
    const subtotal = input.lines.reduce((acc, line) => acc + parseMoney(line.subtotal), 0);
    const lineDiscount = input.lines.reduce((acc, line) => acc + parseMoney(line.discount_amount), 0);
    const lineTax = input.lines.reduce((acc, line) => acc + parseMoney(line.tax_amount), 0);
    const orderDiscountPercent = Number.parseFloat(String(input.order_discount_percent ?? 0)) || 0;
    const orderDiscountFixed = parseMoney(input.order_discount_amount);
    const orderDiscount = orderDiscountFixed > 0 ? orderDiscountFixed : orderDiscountPercent > 0 ? subtotal * (orderDiscountPercent / 100) : 0;
    const discountAmount = lineDiscount + orderDiscount;
    const shippingAmount = parseMoney(input.shipping_amount);
    const totalAmount = subtotal - discountAmount + lineTax + shippingAmount;
    const balanceDue = clampMoneyNonNegative(totalAmount - parseMoney(paidAmount));
    const totalQuantity = input.lines.reduce((acc, _line) => acc + 0, 0);
    return {
        subtotal: subtotal.toFixed(2),
        discount_amount: discountAmount.toFixed(2),
        tax_amount: lineTax.toFixed(2),
        shipping_amount: shippingAmount.toFixed(2),
        total_amount: totalAmount.toFixed(2),
        balance_due: balanceDue,
        total_ordered_quantity: totalQuantity.toFixed(3),
    };
};

export const computeOrderDiscountAmount = (subtotal: string | number, discountType: string, discountPercent?: string | number, discountFixed?: string | number): string => {
    const sub = parseMoney(subtotal);
    if (discountType === "percentage") {
        const percent = Number.parseFloat(String(discountPercent ?? 0)) || 0;
        return (sub * (percent / 100)).toFixed(2);
    }
    if (discountType === "fixed_amount") {
        return multiplyMoney(1, discountFixed ?? 0);
    }
    return "0.00";
};