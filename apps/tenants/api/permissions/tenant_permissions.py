from .base import HasTenantContext, IsTenantAdmin, IsTenantMember, IsTenantOwner


class CanViewTenant(IsTenantMember):
    pass


class CanManageTenant(IsTenantAdmin):
    pass


class CanTransferOwnership(IsTenantOwner):
    pass