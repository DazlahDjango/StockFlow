class TenantScope:
    def __init__(self, tenant):
        self.tenant = tenant

    def __eq__(self, other):
        if not isinstance(other, TenantScope):
            return NotImplemented
        return self.tenant.pk == other.tenant.pk

    def __hash__(self):
        return hash(self.tenant.pk)