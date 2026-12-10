# apps/sales/services/return/return_reason.py

from apps.sales.constants import ReturnDisposition, ReturnReason

__all__ = ["ReturnReasonService"]


class ReturnReasonService:
    @staticmethod
    def list_reasons():
        return [{"value": value, "label": label} for value, label in ReturnReason.choices]

    @staticmethod
    def list_dispositions():
        return [{"value": value, "label": label} for value, label in ReturnDisposition.choices]

    @staticmethod
    def is_valid_reason(value):
        return value in ReturnReason.values

    @staticmethod
    def is_valid_disposition(value):
        return value in ReturnDisposition.values

    @staticmethod
    def requires_details(reason):
        return reason == ReturnReason.OTHER