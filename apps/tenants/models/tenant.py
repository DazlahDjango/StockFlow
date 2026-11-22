from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.common.models import SoftDeleteModel, TimeStampedModel
from apps.tenants.constants import (
    DEFAULT_COUNTRY,
    DEFAULT_CURRENCY,
    DEFAULT_TIMEZONE,
    TENANT_CONTACT_EMAIL_MAX_LENGTH,
    TENANT_CONTACT_PHONE_MAX_LENGTH,
    TENANT_COUNTRY_CODE_LENGTH,
    TENANT_CURRENCY_CODE_LENGTH,
    TENANT_LEGAL_NAME_MAX_LENGTH,
    TENANT_NAME_MAX_LENGTH,
    TENANT_SLUG_MAX_LENGTH,
    TENANT_TIMEZONE_MAX_LENGTH,
    TenantStatus,
)
from apps.tenants.managers import TenantManager
from apps.tenants.models.base import TenantLifecycleMixin
from apps.tenants.validators import validate_country_code, validate_currency_code, validate_tenant_slug, validate_timezone


class Tenant(TenantLifecycleMixin, TimeStampedModel, SoftDeleteModel):
    slug = models.SlugField(_("slug"), max_length=TENANT_SLUG_MAX_LENGTH, unique=True, db_index=True, validators=[MinLengthValidator(2), validate_tenant_slug])
    name = models.CharField(_("name"), max_length=TENANT_NAME_MAX_LENGTH)
    legal_name = models.CharField(_("legal name"), max_length=TENANT_LEGAL_NAME_MAX_LENGTH, blank=True)
    contact_email = models.EmailField(_("contact email"), max_length=TENANT_CONTACT_EMAIL_MAX_LENGTH, blank=True)
    contact_phone = models.CharField(_("contact phone"), max_length=TENANT_CONTACT_PHONE_MAX_LENGTH, blank=True)
    country = models.CharField(_("country"), max_length=TENANT_COUNTRY_CODE_LENGTH, default=DEFAULT_COUNTRY, validators=[validate_country_code])
    currency = models.CharField(_("currency"), max_length=TENANT_CURRENCY_CODE_LENGTH, default=DEFAULT_CURRENCY, validators=[validate_currency_code])
    timezone = models.CharField(_("timezone"), max_length=TENANT_TIMEZONE_MAX_LENGTH, default=DEFAULT_TIMEZONE, validators=[validate_timezone])
    status = models.CharField(_("status"), max_length=16, choices=TenantStatus.choices, default=TenantStatus.ACTIVE, db_index=True)
    suspended_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_tenants", db_index=True)

    objects = TenantManager()

    class Meta:
        verbose_name = _("tenant")
        verbose_name_plural = _("tenants")
        ordering = ["name"]
        indexes = [
            models.Index(fields=["status", "slug"]),
            models.Index(fields=["owner", "status"]),
            models.Index(fields=["is_deleted", "status"]),
        ]

    def __str__(self):
        return self.slug

    def save(self, *args, **kwargs):
        if self.slug:
            self.slug = self.slug.strip().lower()
        if self.country:
            self.country = self.country.strip().upper()
        if self.currency:
            self.currency = self.currency.strip().upper()
        super().save(*args, **kwargs)

    def activate(self, *, by=None):
        self.status = TenantStatus.ACTIVE
        self._apply_activation()
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "suspended_at", "archived_at", "updated_by", "updated_at"])

    def suspend(self, *, by=None):
        self.status = TenantStatus.SUSPENDED
        self._apply_suspension()
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "suspended_at", "archived_at", "updated_by", "updated_at"])

    def archive(self, *, by=None):
        self.status = TenantStatus.ARCHIVED
        self._apply_archive()
        if by is not None:
            self.updated_by = by
        self.save(update_fields=["status", "archived_at", "updated_by", "updated_at"])