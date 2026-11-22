from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.common.models import TimeStampedModel
from apps.tenants.constants import DOMAIN_HOSTNAME_MAX_LENGTH, DomainStatus
from apps.tenants.managers import DomainManager
from apps.tenants.validators import validate_hostname


class TenantDomain(TimeStampedModel):
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE, related_name="domains", db_index=True)
    hostname = models.CharField(_("hostname"), max_length=DOMAIN_HOSTNAME_MAX_LENGTH, unique=True, db_index=True, validators=[validate_hostname])
    status = models.CharField(_("status"), max_length=16, choices=DomainStatus.choices, default=DomainStatus.PENDING, db_index=True)
    verification_token = models.CharField(max_length=64)
    verified_at = models.DateTimeField(null=True, blank=True)
    failed_at = models.DateTimeField(null=True, blank=True)
    is_primary = models.BooleanField(default=False, db_index=True)

    objects = DomainManager()

    class Meta:
        verbose_name = _("tenant domain")
        verbose_name_plural = _("tenant domains")
        ordering = ["-is_primary", "hostname"]
        constraints = [
            models.UniqueConstraint(fields=["tenant"], condition=models.Q(is_primary=True), name="tenants_domain_one_primary_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["hostname", "status"]),
            models.Index(fields=["tenant", "is_primary"]),
        ]

    def __str__(self):
        return f"{self.hostname}@{self.tenant_id}"

    def save(self, *args, **kwargs):
        if self.hostname:
            self.hostname = self.hostname.strip().lower().rstrip(".")
        super().save(*args, **kwargs)

    def mark_verified(self):
        self.status = DomainStatus.VERIFIED
        self.verified_at = timezone.now()
        self.save(update_fields=["status", "verified_at", "updated_at"])

    def mark_failed(self):
        self.status = DomainStatus.FAILED
        self.failed_at = timezone.now()
        self.save(update_fields=["status", "failed_at", "updated_at"])