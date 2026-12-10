import pytest


pytestmark = pytest.mark.django_db


def test_update_location(actor, location):
    from apps.warehouse.services.location.update import LocationUpdateService
    loc = LocationUpdateService.update(actor, location=location, data={"name": "Renamed"})
    assert loc.name == "Renamed"


def test_update_unknown_field_raises(actor, location):
    from apps.warehouse.services.location.update import LocationUpdateService
    from apps.common.exceptions import DomainError
    with pytest.raises(DomainError):
        LocationUpdateService.update(actor, location=location, data={"warehouse_id": "x"})


def test_update_archived_location_raises(actor, warehouse, location):
    from apps.warehouse.services.location import LocationLifecycleService
    from apps.warehouse.services.location.update import LocationUpdateService
    from apps.warehouse.exceptions import LocationArchivedError
    LocationLifecycleService.archive(actor, location=location)
    with pytest.raises(LocationArchivedError):
        LocationUpdateService.update(actor, location=location, data={"name": "X"})


def test_change_status_valid_transition(actor, location):
    from apps.warehouse.services.location.update import LocationUpdateService
    from apps.warehouse.constants import LocationStatus
    loc = LocationUpdateService.change_status(actor, location=location, new_status=LocationStatus.INACTIVE)
    assert loc.status == "inactive"


def test_change_status_invalid_transition_raises(actor, location):
    from apps.warehouse.services.location.update import LocationUpdateService
    from apps.warehouse.constants import LocationStatus
    from apps.common.exceptions import InvalidStateTransition
    with pytest.raises(InvalidStateTransition):
        LocationUpdateService.change_status(actor, location=location, new_status=LocationStatus.ARCHIVED)