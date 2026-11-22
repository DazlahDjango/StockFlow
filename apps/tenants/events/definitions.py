from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class DomainEvent:
    name: str
    occurred_at: datetime
    tenant_id: int
    actor_id: int | None
    payload: dict = field(default_factory=dict)


@dataclass(frozen=True)
class TenantCreated(DomainEvent):
    name: str = "tenant.created"


@dataclass(frozen=True)
class TenantSuspended(DomainEvent):
    name: str = "tenant.suspended"


@dataclass(frozen=True)
class TenantArchived(DomainEvent):
    name: str = "tenant.archived"


@dataclass(frozen=True)
class MembershipInvited(DomainEvent):
    name: str = "membership.invited"


@dataclass(frozen=True)
class MembershipAccepted(DomainEvent):
    name: str = "membership.accepted"


@dataclass(frozen=True)
class MembershipRoleChanged(DomainEvent):
    name: str = "membership.role_changed"