from rest_framework.throttling import ScopedRateThrottle


class ProcurementReadThrottle(ScopedRateThrottle):
    scope = "pro-procurement-read"


class ProcurementWriteThrottle(ScopedRateThrottle):
    scope = "pro-procurement-write"


class ProcurementExportThrottle(ScopedRateThrottle):
    scope = "pro-procurement-export"


class ProcurementReceiptThrottle(ScopedRateThrottle):
    scope = "pro-procurement-receipt"


class ProcurementApprovalThrottle(ScopedRateThrottle):
    scope = "pro-procurement-approval"


class ProcurementSequenceThrottle(ScopedRateThrottle):
    scope = "pro-procurement-sequence"


class ProcurementSettingsThrottle(ScopedRateThrottle):
    scope = "pro-procurement-settings"