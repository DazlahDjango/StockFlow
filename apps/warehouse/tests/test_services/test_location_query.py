import pytest


pytestmark = pytest.mark.django_db


def test_get_location(actor, warehouse, location):
    from apps.warehouse.services.location import LocationQueryService
    loc = LocationQueryService.get(actor, warehouse=warehouse, location_id=location.pk)
    assert loc.pk == location.pk


def test_get_missing_location_raises(actor, warehouse):
    from apps.warehouse.services.location import LocationQueryService
    from apps.warehouse.exceptions import LocationNotFoundError
    with pytest.raises(LocationNotFoundError):
        LocationQueryService.get(actor, warehouse=warehouse, location_id="00000000-0000-0000-0000-000000000000")


def test_tree_returns_all(actor, warehouse, location, child_location):
    from apps.warehouse.services.location import LocationQueryService
    qs = LocationQueryService.tree(actor, warehouse=warehouse)
    ids = list(qs.values_list("pk", flat=True))
    assert location.pk in ids
    assert child_location.pk in ids


def test_defaults_returns_none_when_unset(actor, warehouse):
    from apps.warehouse.services.location import LocationQueryService
    defaults = LocationQueryService.defaults(actor, warehouse=warehouse)
    assert defaults["receiving"] is None
    assert defaults["dispatch"] is None