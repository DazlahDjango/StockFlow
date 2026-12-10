# Deployment check and OpenAPI troubleshooting

**Status:** First cleanup pass completed on 2026-12-10. The original findings are saved in [issues.md](./issues.md).

## What the original check reported

The saved `manage.py check --deploy` output contained 366 findings:

- 239 `drf_spectacular.W001` warnings, including unresolved authentication, path parameter types, serializer-method fields, and duplicate operation IDs.
- 121 `drf_spectacular.W002` warnings for views without a discoverable serializer.
- Six Django deployment-security warnings. The command used the development settings, so several of these reflected development configuration rather than production configuration.

## Fixes applied

### Tenant URL patterns

The tenant URL patterns previously embedded a slug regex containing `{0,62}` in `re_path`. Schema generation interpreted the braces as path parameters (`0` and `62`), producing invalid-looking path metadata and repeated warnings.

In [apps/tenants/api/urls.py](../../apps/tenants/api/urls.py):

- `TenantSlugConverter` expresses the existing lowercase slug pattern as a Django path converter.
- Integer path components now use Django's `<int:...>` converter, allowing schema generation to infer their types.
- `_tenant_view` consumes the `tenant_slug` URL argument before calling the view. The previous regex did not pass the slug as a view keyword argument; without this wrapper, endpoints whose handlers do not accept `tenant_slug` return HTTP 500.

### DRF Spectacular schema

In [apps/common/api/schema.py](../../apps/common/api/schema.py):

- `TenantAwareJWTAuthenticationScheme` registers the custom JWT authenticator as HTTP bearer authentication. The extension must use `target_class` so Spectacular can match the authenticator.
- `TenantAwareAutoSchema` recognizes ViewSet `list` actions before serializer inference, preventing list/detail GET operations from receiving colliding operation IDs.
- Operation IDs include relevant non-tenant path parameters, making detail operations unique.
- Path parameters are resolved from Django converters or regexes, with explicit integer hints for custom paths. Tenant slug remains a string.
- FilterSet classes are excluded from the DRF filter-backend list; a FilterSet is not itself a DRF filter backend and attempting to inspect it caused schema generation to fail.
- Custom viewsets received `.none()` querysets as model metadata so schema generation can inspect field types without querying data. These do not replace the viewsets' runtime service/query logic.

Serializer method return types were added for session, user, and stock-balance serializers. Explicit schema fields describe the profile and permissions method fields. The common app imports the schema module during app startup so the authentication extension is registered before schema generation.

### Deployment security checks

[config/settings/production.py](../../config/settings/production.py) already enables HTTPS redirects, HSTS, and secure cookies by default. The `manage.py` entry point defaults to development settings, so running `check --deploy` without selecting production settings reports development-only warnings.

The remaining production warning is `security.W009`: Django considers the configured `SECRET_KEY` too weak. The key is loaded from the environment in [config/settings/base.py](../../config/settings/base.py). It was not read, displayed, or changed during this work. Set a strong, random production key through your secret-management mechanism; do not commit it. Changing it can invalidate signed data such as sessions and tokens.

## Verification

Tenant endpoint regressions passed, including the invalid-input and 500-guard cases:

```powershell
py -m pytest apps\tenants\tests\test_endpoints\ -q
```

`git diff --check` passed.

To run the deployment check against production settings rather than the development default:

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.production"
py manage.py check --deploy
```

The production-settings check after these changes reported **122 findings**: 121 `drf_spectacular.W002` serializer-discovery warnings and one `security.W009` secret-key warning. The W001 warnings are resolved. W002 warnings remain because those views need endpoint-accurate request/response serializer declarations; they were not suppressed or replaced with generic schemas.
