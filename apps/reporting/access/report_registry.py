# apps/reporting/access/report_registry.py
from dataclasses import dataclass
from importlib import import_module
from typing import Optional

__all__ = [
    "ReportDefinition",
    "ReportRegistry",
    "get_report_definition",
    "list_report_definitions",
    "resolve_report_provider",
    "register_all_report_definitions",
]


@dataclass(frozen=True)
class ReportDefinition:
    key: str
    permission: str
    provider: str
    warehouse_scope: bool = False
    label: str = ""
    category: str = ""
    description: str = ""
    tenant_settings_key: Optional[str] = None

    def __post_init__(self):
        if not self.permission:
            raise ValueError(f"Report {self.key!r} is missing a permission code.")
        if not self.provider or ":" not in self.provider:
            raise ValueError(f"Report {self.key!r} provider must be 'module:callable'.")
        module_path, callable_name = self.provider.split(":", 1)
        if not module_path or not callable_name:
            raise ValueError(f"Report {self.key!r} provider is malformed: {self.provider!r}.")

    @property
    def module_path(self) -> str:
        return self.provider.split(":", 1)[0]

    @property
    def callable_name(self) -> str:
        return self.provider.split(":", 1)[1]


class ReportRegistry:
    _definitions: dict[str, ReportDefinition] = {}

    @classmethod
    def register(cls, definition: ReportDefinition) -> None:
        if definition.key in cls._definitions:
            raise ValueError(f"Duplicate report key: {definition.key!r}")
        cls._definitions[definition.key] = definition

    @classmethod
    def get(cls, key: str) -> ReportDefinition:
        try:
            return cls._definitions[key]
        except KeyError:
            raise KeyError(f"Unknown report key: {key!r}")

    @classmethod
    def has(cls, key: str) -> bool:
        return key in cls._definitions

    @classmethod
    def list(cls, *, category: Optional[str] = None, permission: Optional[str] = None) -> list[ReportDefinition]:
        results = list(cls._definitions.values())
        if category:
            results = [d for d in results if d.category == category]
        if permission:
            results = [d for d in results if d.permission == permission]
        return results

    @classmethod
    def clear(cls) -> None:
        cls._definitions.clear()


def get_report_definition(key: str) -> ReportDefinition:
    return ReportRegistry.get(key)


def list_report_definitions(*, category: Optional[str] = None, permission: Optional[str] = None) -> list[ReportDefinition]:
    return ReportRegistry.list(category=category, permission=permission)


def resolve_report_provider(key: str):
    definition = ReportRegistry.get(key)
    module = import_module(definition.module_path)
    return getattr(module, definition.callable_name)


def register_all_report_definitions() -> None:
    from apps.reporting.access.accounts_report_registry import register_accounts_report_definitions
    from apps.reporting.access.catalog_report_registry import register_catalog_report_definitions
    from apps.reporting.access.inventory_report_registry import register_inventory_report_definitions
    from apps.reporting.access.procurement_report_registry import register_procurement_report_definitions
    from apps.reporting.access.reporting_report_registry import register_reporting_report_definitions
    from apps.reporting.access.sales_report_registry import register_sales_report_definitions
    from apps.reporting.access.suppliers_report_registry import register_suppliers_report_definitions
    from apps.reporting.access.tenants_report_registry import register_tenants_report_definitions
    from apps.reporting.access.warehouse_report_registry import register_warehouse_report_definitions
    register_accounts_report_definitions()
    register_tenants_report_definitions()
    register_catalog_report_definitions()
    register_warehouse_report_definitions()
    register_suppliers_report_definitions()
    register_procurement_report_definitions()
    register_inventory_report_definitions()
    register_sales_report_definitions()
    register_reporting_report_definitions()