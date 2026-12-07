from django.db import models

from apps.common.managers import TenantScopedManager
from apps.procurement.querysets.base import ProcurementQuerySet


class ProcurementManager(TenantScopedManager.from_queryset(ProcurementQuerySet)):
    pass