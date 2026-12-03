# apps/catalog/tasks/integrity.py

import logging

from celery import shared_task

from apps.catalog.exceptions import CatalogIntegrityError
from apps.catalog.models import Product, ProductImage, ProductVariant
from apps.catalog.services.audit import CatalogAudit

logger = logging.getLogger(__name__)

__all__ = ["reconcile_catalog_integrity"]


@shared_task(bind=True, name="apps.catalog.tasks.integrity.reconcile_catalog_integrity", max_retries=2, default_retry_delay=300)
def reconcile_catalog_integrity(self, *, tenant_id=None):
    try:
        from apps.tenants.models import Tenant
        tenants = Tenant.objects.filter(is_active=True) if tenant_id is None else Tenant.objects.filter(pk=tenant_id)
        report = []
        for tenant in tenants:
            issues = _check_tenant(tenant)
            if issues:
                CatalogAudit.record(
                    event_code="catalog.reconciliation_completed",
                    tenant=tenant,
                    metadata={"issues": issues},
                )
                report.append({"tenant_id": str(tenant.pk), "issues": issues})
        logger.info("catalog.reconcile_integrity completed", extra={"tenants": len(report)})
        return {"tenants_checked": len(tenants), "tenants_with_issues": len(report), "report": report}
    except Exception as exc:
        logger.exception("catalog.reconcile_integrity failed")
        raise self.retry(exc=exc)


def _check_tenant(tenant):
    issues = {"missing_slug": 0, "missing_sku": 0, "duplicate_primary_image": 0, "variant_without_product": 0}
    issues["missing_slug"] = Product.all_objects.filter(tenant=tenant, slug="", is_deleted=False).count()
    issues["missing_sku"] = Product.all_objects.filter(tenant=tenant, sku="", is_deleted=False).count()
    duplicates = ProductImage.objects.filter(tenant=tenant, is_deleted=False, is_primary=True).values("product_id").annotate(count=__import__("django").db.models.Count("id")).filter(count__gt=1)
    issues["duplicate_primary_image"] = duplicates.count()
    issues["variant_without_product"] = ProductVariant.all_objects.filter(tenant=tenant, product__isnull=True).count()
    return {k: v for k, v in issues.items() if v}