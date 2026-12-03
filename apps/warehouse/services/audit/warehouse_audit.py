from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit, record_security_event

__all__ = ["WarehouseAudit", "WAREHOUSE_AUDIT_TARGET_PREFIX"]

WAREHOUSE_AUDIT_TARGET_PREFIX = "warehouse"

_FALLBACK_ACTIONS = {
    "warehouse.warehouse_created": AuditAction.CREATE,
    "warehouse.warehouse_updated": AuditAction.UPDATE,
    "warehouse.warehouse_activated": AuditAction.UPDATE,
    "warehouse.warehouse_deactivated": AuditAction.UPDATE,
    "warehouse.warehouse_suspended": AuditAction.UPDATE,
    "warehouse.warehouse_resumed": AuditAction.UPDATE,
    "warehouse.warehouse_archived": AuditAction.SOFT_DELETE,
    "warehouse.warehouse_restored": AuditAction.RESTORE,
    "warehouse.warehouse_deleted": AuditAction.SOFT_DELETE,
    "warehouse.warehouse_set_default": AuditAction.UPDATE,
    "warehouse.warehouse_unset_default": AuditAction.UPDATE,
    "warehouse.settings_created": AuditAction.CREATE,
    "warehouse.settings_updated": AuditAction.UPDATE,
    "warehouse.settings_reset": AuditAction.UPDATE,
    "warehouse.location_created": AuditAction.CREATE,
    "warehouse.location_updated": AuditAction.UPDATE,
    "warehouse.location_moved": AuditAction.UPDATE,
    "warehouse.location_archived": AuditAction.SOFT_DELETE,
    "warehouse.location_restored": AuditAction.RESTORE,
    "warehouse.location_deleted": AuditAction.SOFT_DELETE,
    "warehouse.location_set_default": AuditAction.UPDATE,
    "warehouse.location_unset_default": AuditAction.UPDATE,
    "warehouse.assignment_created": AuditAction.CREATE,
    "warehouse.assignment_updated": AuditAction.UPDATE,
    "warehouse.assignment_revoked": AuditAction.UPDATE,
    "warehouse.assignment_suspended": AuditAction.UPDATE,
    "warehouse.assignment_resumed": AuditAction.UPDATE,
    "warehouse.assignment_set_primary": AuditAction.UPDATE,
    "warehouse.assignment_deleted": AuditAction.SOFT_DELETE,
    "warehouse.capacity_created": AuditAction.CREATE,
    "warehouse.capacity_updated": AuditAction.UPDATE,
    "warehouse.capacity_enabled": AuditAction.UPDATE,
    "warehouse.capacity_disabled": AuditAction.UPDATE,
    "warehouse.capacity_deleted": AuditAction.SOFT_DELETE,
    "warehouse.export_generated": AuditAction.EXPORT,
    "warehouse.import_completed": AuditAction.IMPORT,
    "warehouse.reconciliation_completed": AuditAction.POST,
}


class WarehouseAudit:
    TARGET_WAREHOUSE = f"{WAREHOUSE_AUDIT_TARGET_PREFIX}.warehouse"
    TARGET_WAREHOUSE_SETTINGS = f"{WAREHOUSE_AUDIT_TARGET_PREFIX}.warehouse_settings"
    TARGET_LOCATION = f"{WAREHOUSE_AUDIT_TARGET_PREFIX}.location"
    TARGET_ASSIGNMENT = f"{WAREHOUSE_AUDIT_TARGET_PREFIX}.user_assignment"
    TARGET_CAPACITY = f"{WAREHOUSE_AUDIT_TARGET_PREFIX}.capacity"

    @staticmethod
    def _resolve_action(event_code):
        return _FALLBACK_ACTIONS.get(event_code, AuditAction.UPDATE)

    @staticmethod
    def _base_metadata(event_code, metadata):
        payload = {"warehouse_event": event_code}
        if metadata:
            payload.update(metadata)
        return payload

    @classmethod
    def record(cls, *, event_code, actor=None, tenant=None, target_type=None, target_id=None, before=None, after=None, metadata=None, request=None):
        return record_audit(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target_type=target_type,
            target_id=target_id,
            before=before,
            after=after,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )

    @classmethod
    def record_warehouse(cls, *, warehouse, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or warehouse.tenant,
            target_type=cls.TARGET_WAREHOUSE,
            target_id=str(warehouse.pk),
            before=before,
            after=warehouse,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_settings(cls, *, settings, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or settings.tenant,
            target_type=cls.TARGET_WAREHOUSE_SETTINGS,
            target_id=str(settings.pk),
            before=before,
            after=settings,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_location(cls, *, location, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or location.tenant,
            target_type=cls.TARGET_LOCATION,
            target_id=str(location.pk),
            before=before,
            after=location,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_assignment(cls, *, assignment, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or assignment.tenant,
            target_type=cls.TARGET_ASSIGNMENT,
            target_id=str(assignment.pk),
            before=before,
            after=assignment,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_capacity(cls, *, capacity, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or capacity.tenant,
            target_type=cls.TARGET_CAPACITY,
            target_id=str(capacity.pk),
            before=before,
            after=capacity,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_security(cls, *, actor=None, tenant=None, event_code="warehouse.security_event", target=None, metadata=None, request=None):
        return record_security_event(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target=target,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )