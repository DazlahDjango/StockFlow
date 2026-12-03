Throttle scopes all start with cat-- per your instruction: cat--burst, cat--sustained, cat--write, cat--export. Add these to REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] in config/settings/base.py:

python
"DEFAULT_THROTTLE_RATES": {
    ...
    "cat--burst": "120/min",
    "cat--sustained": "2000/hour",
    "cat--write": "60/min",
    "cat--export": "10/hour",
},
CatalogWriteThrottle subclasses ScopedRateThrottle and skips GET/HEAD/OPTIONS — so views can attach it globally and only writes get throttled. Views set catalog_write_scope = "cat--write" (or a finer scope if you later split per-resource write scopes).

All throttle cache keys are namespaced by tenant_id — so one tenant hammering the API cannot starve another tenant on a shared cache. Fail-closed: no tenant = "no-tenant" prefix (still throttles, just in a shared bucket, and that bucket should only be reachable by unauthenticated or pre-tenant-resolution endpoints).

Pagination classes are all standard DRF subclasses with a consistent response envelope: count/num_pages/page/page_size/next/previous/results for page-number, count/limit/offset/next/previous/results for limit-offset, next/previous/page_size/results for cursor. Defaults are conservative (25–50) with a hard max of 200 to prevent accidental full-table scans.

All filters mirror the model fields exactly — every boolean flag, every choice enum, every range on decimal fields, every timestamp range, every FK lookup, plus _in variants for bulk filtering. is_deleted is exposed but the default queryset from the view layer should already exclude deleted rows unless is_deleted=true is explicitly requested — views must handle that.

BaseInFilter on *_in fields uses comma-separated values (e.g. ?status_in=active,draft). This is intentional — it allows a single round-trip for bulk filtering rather than requiring client-side fan-out.

No cross-field filter on Product like low_stock or in_stock — those live in inventory, not catalog, per our earlier boundary decision. The catalog filter surface is purely master-data fields.

filter_has_checksum on ProductImageFilter is the one non-trivial filter — lets admins find images missing checksum (integrity task input).

CatalogCursorPagination defaults to -created_at, -id ordering. Any view using it must order by those fields or a compatible tuple — document this in the API contract.

Missing filter pieces that might come up later: tags (JSONField contains filter) on Product, and metadata (JSONField) on all models. I've left those out because JSON lookups depend on the DB backend (Postgres @>) and want your explicit approval before committing to that query surface. If you want them, say so and I'll add.

Three serializers per resource, matching intent:

*CreateSerializer /*UpdateSerializer — plain Serializer subclasses, validating only what the client may send. FKs are UUIDField + a validate_<field> that resolves the UUID to a live, same-tenant model instance. Services then receive already-resolved objects, not UUIDs.

*ListSerializer — ModelSerializer with a lean field set. No nested expansion, no counts. Designed for paginated list endpoints where the payload must stay small.

*DetailSerializer — ModelSerializer with the full field set + computed counts (children_count, product_count, variant_count, image_count, attribute_count) and display-friendly FK labels (category_name, unit_of_measure_code, attribute_code, product_sku). These counts come from the querysets' with_*_counts() annotations — views must apply them.

Update serializers are all partial-friendly by design — every field is required=False. The view can call serializer = UpdateSerializer(data=..., partial=True) or omit partial and use validated_data filtering to build the patch payload. Services already handle "field not in payload" via if "field" in payload: so this is safe.

FK validation is done in serializers, not services. Every validate_<fk> resolves UUID → model scoped to the tenant, raises a clean ValidationError on miss. This means views and services receive real instances, not UUIDs, so no second tenant check is needed downstream (though services still assert tenant on the actor, not the object).

ProductAttributeValueCreateSerializer.validate enforces the product XOR variant invariant at serializer level before it reaches the model's DB check constraints. The model still has the checks as a hard floor; this gives the client a clean 400 instead of a 500 from a constraint violation.

value_type on ProductAttribute is a ChoiceField in the create/update serializers (uses AttributeValueType.choices), even though the model is a plain CharField (per our earlier decision to make attribute types tenant-customizable later). If you later move value_type to a tenant lookup, only the serializer needs to change from ChoiceField to PrimaryKeyRelatedField.

All validate_* FK resolvers assume self.context["tenant"] — views must pass context={"tenant": request.tenant, "request": request, "actor": request.catalog_actor} when instantiating. This is the DRF convention and matches the rest of your API surface.

ProductAttributeValueCreateSerializer.value_json is exposed as JSONField with no schema restriction — the model's validation_rules on the parent attribute is what gates this, enforced by ProductAttributeValueService._validate_value_payload at service time. The serializer is permissive by design so tenant-defined attribute schemas can evolve without migrations.

No Meta.model on create/update serializers — intentional. They are plain Serializer subclasses because the services take (actor, tenant, payload_dict, request) and do the model construction themselves. This preserves the §9.4 rule that model construction lives in services, not serializers.

List vs Detail field split is deliberate:

List: id, name, sku, status, timestamps, FK ids only. No JSON blobs, no long text, no nested counts.

Detail: everything, including metadata, created_by, updated_by, computed counts, and display labels.

This keeps list endpoints cheap to render and detail endpoints self-contained for a detail view or edit form.

ProductImageCreateSerializer validates variant resolves to a live same-tenant variant, but the "variant belongs to this product" check stays in the service (CatalogAssertions.assert_variant_belongs_to_product) — the serializer doesn't know the product because it's set by the URL in the view. Views must pass the product instance via serializer.save() — or better, call ProductImageService.add_image(actor=..., tenant=..., product=product_from_url, payload=validated_data, ...) directly.

CatalogBaseViewSet centralizes the boilerplate that was duplicated across every view: get_actor, get_tenant, get_serializer_context, paginate, list_response. Every concrete viewset subclasses it. This keeps the concrete views focused on wiring service calls to HTTP verbs.

list() methods take a queryset from the service layer first, then filter it in the view with the Django Filter class. This is a deliberate split:

The service layer's list_<entity> methods enforce tenant + policy + return the base queryset.

The filter class narrows by request params — purely a view concern.

This means unauthorized access can't slip through via a filter class that bypasses tenant scope.

catalog_required_policies = () on every viewset. The actual permission is enforced inside the service layer (CatalogAssertions.assert_policy). The DRF permission class CatalogPolicyPermission is wired but doesn't check anything unless the view declares policies. That's intentional — policies are enforced at the service level, which is where "role may do X to resource Y" is decided. If you want to also gate at the DRF level (defense in depth), set catalog_required_policies = ("catalog.product.create",) on the specific method via get_permissions(). This is a design decision I want you to confirm before I add method-level DRF gating.

restore actions query all_objects() — because the default manager excludes soft-deleted rows. This is the one place views bypass the default manager. Correct and intentional.

Soft delete on destroy() delegates to SoftDeleteService.* — so the "restore" endpoint on the same resource operates on the row that was just soft-deleted. This is the standard soft-delete/restore lifecycle and matches the common SoftDeleteModel contract.

ProductImageViewSet.create requires product in the payload — because image creation needs a parent product, and the view is the right place to resolve product_id → Product (same pattern as ProductVariantViewSet.create). If you want nested URLs like /products/{product_id}/images/, that's a different URL structure — tell me and we adjust urls.py accordingly.

ProductAttributeValueViewSet.create resolves attribute, product, and variant in the view before delegating to the service — because the service's set_attribute_value signature expects actual model instances. Same pattern as above.

ProductViewSet.variants is a convenience sub-resource endpoint — GET /products/{id}/variants/ returns the variants for a product via the standard list machinery. Good for clients that need the whole variant tree in one call.

ProductAttributeViewSet.values is the mirror sub-resource endpoint — GET /attributes/{id}/values/ returns all attribute values for that attribute. Useful for "show me every product using this attribute".

No bulk operations yet — no bulk_create, no bulk_update, no batch soft-delete. Every action is one resource at a time. If you want batch endpoints (POST /products/bulk/ etc.), say so and I'll add a bulk.py view file with proper transaction + policy handling.

No @action(detail=False) for options on any viewset — the base class has a stub, but it's not used. If you want a per-resource enum endpoint (GET /products/options/ returning all valid statuses, product types, lifecycle stages), that's a small addition per viewset.

Views never call serializer.save() — they extract validated_data and pass it to the service. This preserves the invariant that model construction lives in the service layer (§9.4). The serializer only validates shape/tenant membership; the service does the business logic + DB writes + audit.

URL layout follows the tenant-scoped pattern — /api/t/{tenant_slug}/catalog/.... Every catalog endpoint requires a resolved tenant, matching the TenantContextMiddleware + CatalogTenantPermission requirement from earlier layers. There is no /api/catalog/ unscoped variant — catalog is tenant-scoped by definition, and exposing an unscoped path would invite leaks.

catalog_router is exported and reusable. If you later want a non-versioned or alternative prefix, you can remount it under a different path without rewriting views. catalog_urlpatterns is the ready-to-mount catalog_router.urls list.

namespace="catalog" on the include, with the app_name convention, so reverse lookups are catalog:category-list, catalog:product-detail, catalog:product-archive, etc. Every viewset has a basename matching its URL segment so the generated URL names are stable and predictable.

No trailing slashes on include mount points — Django normalizes them. The router itself uses trailing_slash=True (DRF default) so endpoint URLs end in /.

product-attributes and product-variants and product-images are mounted as top-level collections rather than nested under products/ — this matches how the views were written (create takes product in the body, not in the URL). If you later want nested routing (/products/{id}/variants/), we add a nested router (e.g. drf-nested-routers) as an additional mount without breaking the flat routes. The flat routes stay for clients that need a variant by ID without knowing its parent product.

product-attribute-values is its own top-level collection because ProductAttributeValue is a first-class model with its own identity — a value row belongs to (attribute, product|variant), and clients need to fetch/update/delete a single value by ID. The GET /product-attributes/{id}/values/ sub-endpoint on ProductAttributeViewSet provides the reverse navigation.

No api/v1/ prefix. Per your instruction, we're only using api/. If you later want a version segment, mount becomes path("api/v1/t/<slug:tenant_slug>/catalog/", ...) — one line change in config/urls.py, nothing in catalog changes.

catalog_urlpatterns is a list, not an urlpatterns tuple — DRF routers return a list, and include() accepts it. This means it can be mounted with or without namespace; I used include((catalog_urlpatterns, "catalog"), namespace="catalog") to preserve the explicit namespace across potential refactors.

No public catalog endpoints — unlike accounts which has public_auth_urlpatterns, catalog has no unauthenticated surface. If you later want a public "storefront" catalog (e.g., a customer-facing product browse API), that would be a separate app (catalog_public) rather than a mode on this one — flag now if that's on the roadmap, because it changes the permission and tenant model.

Schema and docs are mounted at /api/schema/ and /api/docs/ unchanged — the spectacular SpectacularAPIView will automatically pick up catalog routers because they're regular DRF viewsets with the standard generics/actions. No extra registration needed.
