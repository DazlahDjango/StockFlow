# apps/sales/access/__init__.py

from apps.sales.access.actor import SalesActor, SalesActorResolver, resolve_sales_actor, require_sales_actor
from apps.sales.access.policies import SalesPolicyCode, SALES_POLICIES, register_sales_policies
from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.registry import SalesResourceType, SALES_RESOURCES, register_sales_resources
from apps.sales.access.scoping import SalesScoping

__all__ = [
    "SalesActor",
    "SalesActorResolver",
    "resolve_sales_actor",
    "require_sales_actor",
    "SalesPolicyCode",
    "SALES_POLICIES",
    "register_sales_policies",
    "SalesAssertions",
    "SalesResourceType",
    "SALES_RESOURCES",
    "register_sales_resources",
    "SalesScoping",
]