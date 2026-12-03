# apps/catalog/access/policies.py

from apps.accounts.access.policies import Policy, PolicyDecision, PolicyRegistry

__all__ = ["Policy", "PolicyDecision", "PolicyRegistry", "CATALOG_POLICIES", "register_catalog_policies"]


CATALOG_POLICIES = (
    Policy(code="catalog.category.view", description="View categories", required_permissions=frozenset({"catalog.category.view"})),
    Policy(code="catalog.category.create", description="Create a category", required_permissions=frozenset({"catalog.category.create"})),
    Policy(code="catalog.category.update", description="Update a category", required_permissions=frozenset({"catalog.category.update"})),
    Policy(code="catalog.category.delete", description="Delete a category", required_permissions=frozenset({"catalog.category.delete"})),
    Policy(code="catalog.category.archive", description="Archive a category", required_permissions=frozenset({"catalog.category.archive"}), requires_admin=False),
    Policy(code="catalog.category.restore", description="Restore a soft-deleted category", required_permissions=frozenset({"catalog.category.restore"}), requires_admin=True),
    Policy(code="catalog.unit_of_measure.view", description="View units of measure", required_permissions=frozenset({"catalog.unit_of_measure.view"})),
    Policy(code="catalog.unit_of_measure.create", description="Create a unit of measure", required_permissions=frozenset({"catalog.unit_of_measure.create"})),
    Policy(code="catalog.unit_of_measure.update", description="Update a unit of measure", required_permissions=frozenset({"catalog.unit_of_measure.update"})),
    Policy(code="catalog.unit_of_measure.delete", description="Delete a unit of measure", required_permissions=frozenset({"catalog.unit_of_measure.delete"})),
    Policy(code="catalog.unit_of_measure.restore", description="Restore a soft-deleted unit of measure", required_permissions=frozenset({"catalog.unit_of_measure.restore"}), requires_admin=True),
    Policy(code="catalog.product.view", description="View products", required_permissions=frozenset({"catalog.product.view"})),
    Policy(code="catalog.product.create", description="Create a product", required_permissions=frozenset({"catalog.product.create"})),
    Policy(code="catalog.product.update", description="Update a product", required_permissions=frozenset({"catalog.product.update"})),
    Policy(code="catalog.product.delete", description="Delete a product", required_permissions=frozenset({"catalog.product.delete"})),
    Policy(code="catalog.product.archive", description="Archive a product", required_permissions=frozenset({"catalog.product.archive"}), requires_admin=False),
    Policy(code="catalog.product.restore", description="Restore a soft-deleted product", required_permissions=frozenset({"catalog.product.restore"}), requires_admin=True),
    Policy(code="catalog.product.publish", description="Publish a product (activate)", required_permissions=frozenset({"catalog.product.publish"}), requires_admin=False),
    Policy(code="catalog.product.discontinue", description="Discontinue a product", required_permissions=frozenset({"catalog.product.discontinue"}), requires_admin=False),
    Policy(code="catalog.product.export", description="Export product catalog data", required_permissions=frozenset({"catalog.product.export"}), requires_admin=True),
    Policy(code="catalog.product_attribute.view", description="View product attributes", required_permissions=frozenset({"catalog.product_attribute.view"})),
    Policy(code="catalog.product_attribute.create", description="Create a product attribute", required_permissions=frozenset({"catalog.product_attribute.create"})),
    Policy(code="catalog.product_attribute.update", description="Update a product attribute", required_permissions=frozenset({"catalog.product_attribute.update"})),
    Policy(code="catalog.product_attribute.delete", description="Delete a product attribute", required_permissions=frozenset({"catalog.product_attribute.delete"})),
    Policy(code="catalog.product_attribute.manage", description="Manage tenant product attribute definitions", required_permissions=frozenset({"catalog.product_attribute.manage"}), requires_admin=True),
    Policy(code="catalog.product_variant.view", description="View product variants", required_permissions=frozenset({"catalog.product_variant.view"})),
    Policy(code="catalog.product_variant.create", description="Create a product variant", required_permissions=frozenset({"catalog.product_variant.create"})),
    Policy(code="catalog.product_variant.update", description="Update a product variant", required_permissions=frozenset({"catalog.product_variant.update"})),
    Policy(code="catalog.product_variant.delete", description="Delete a product variant", required_permissions=frozenset({"catalog.product_variant.delete"})),
    Policy(code="catalog.product_variant.archive", description="Archive a product variant", required_permissions=frozenset({"catalog.product_variant.archive"}), requires_admin=False),
    Policy(code="catalog.product_variant.restore", description="Restore a soft-deleted product variant", required_permissions=frozenset({"catalog.product_variant.restore"}), requires_admin=True),
    Policy(code="catalog.product_image.view", description="View product images", required_permissions=frozenset({"catalog.product_image.view"})),
    Policy(code="catalog.product_image.create", description="Add a product image", required_permissions=frozenset({"catalog.product_image.create"})),
    Policy(code="catalog.product_image.update", description="Update a product image", required_permissions=frozenset({"catalog.product_image.update"})),
    Policy(code="catalog.product_image.delete", description="Delete a product image", required_permissions=frozenset({"catalog.product_image.delete"})),
    Policy(code="catalog.product_image.set_primary", description="Set a product's primary image", required_permissions=frozenset({"catalog.product_image.set_primary"})),
    Policy(code="catalog.sku.manage", description="Manage tenant SKU registry and generation policy", required_permissions=frozenset({"catalog.sku.manage"}), requires_admin=True),
    Policy(code="catalog.reconciliation.run", description="Run catalog integrity reconciliation", required_permissions=frozenset({"catalog.reconciliation.run"}), requires_admin=True),
    Policy(code="catalog.export", description="Export catalog data", required_permissions=frozenset({"catalog.export"}), requires_admin=True),
)


def register_catalog_policies():
    for policy in CATALOG_POLICIES:
        PolicyRegistry.register(policy)