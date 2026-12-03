from apps.warehouse.querysets.base import AssignmentScopedQuerySet


class AssignmentQuerySet(AssignmentScopedQuerySet):
    def detailed(self):
        return self.select_related("user", "warehouse", "created_by", "updated_by")

    def for_user_in_tenant(self, tenant, user):
        if tenant is None or user is None:
            return self.none()
        return self.filter(tenant=tenant, user=user, is_deleted=False)

    def warehouse_ids_for_user(self, tenant, user):
        return self.for_user_in_tenant(tenant, user).filter(status="active").values_list("warehouse_id", flat=True)