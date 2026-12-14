# apps/reporting/access/registry.py
from apps.accounts.access.registry import ResourceDefinition, ResourceRegistry, ResourceType

__all__ = [
    "ResourceDefinition",
    "ResourceRegistry",
    "ResourceType",
    "ReportingResourceType",
    "REPORTING_RESOURCES",
    "register_reporting_resources",
]


class ReportingResourceType(str):
    SNAPSHOT = "reporting.snapshot"
    AGGREGATE = "reporting.aggregate"
    ACTIVITY_FEED = "reporting.activity_feed"
    EXPORT_JOB = "reporting.export_job"
    SAVED_REPORT = "reporting.saved_report"
    REPORT_RUN = "reporting.report_run"


REPORTING_RESOURCES = (
    ResourceDefinition(
        resource_type=ReportingResourceType.SNAPSHOT,
        tenant_scoped=True,
        owner_scoped=False,
        soft_deleted=True,
        audited=True,
        description="Daily stock, movement, sales, procurement, supplier and warehouse snapshots",
    ),
    ResourceDefinition(
        resource_type=ReportingResourceType.AGGREGATE,
        tenant_scoped=True,
        owner_scoped=False,
        soft_deleted=True,
        audited=True,
        description="Period aggregate projections per reporting domain",
    ),
    ResourceDefinition(
        resource_type=ReportingResourceType.ACTIVITY_FEED,
        tenant_scoped=True,
        owner_scoped=False,
        soft_deleted=True,
        audited=True,
        description="Cross-app activity feed projection",
    ),
    ResourceDefinition(
        resource_type=ReportingResourceType.EXPORT_JOB,
        tenant_scoped=True,
        owner_scoped=True,
        soft_deleted=True,
        audited=True,
        description="Asynchronous report export job",
    ),
    ResourceDefinition(
        resource_type=ReportingResourceType.SAVED_REPORT,
        tenant_scoped=True,
        owner_scoped=True,
        soft_deleted=True,
        audited=True,
        description="Saved report definition",
    ),
    ResourceDefinition(
        resource_type=ReportingResourceType.REPORT_RUN,
        tenant_scoped=True,
        owner_scoped=False,
        soft_deleted=True,
        audited=True,
        description="Report execution record",
    ),
)


def register_reporting_resources() -> None:
    for definition in REPORTING_RESOURCES:
        ResourceRegistry.register(definition)