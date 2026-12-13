import pytest
from apps.accounts.constants import NOTIFICATION_CHANNEL_CHOICES
from apps.accounts.services.profile.preferences import UserPreferencesService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestPreferences:
    def test_get_creates_defaults(self):
        user = UserFactory()
        prefs = UserPreferencesService.get(user=user)
        assert prefs.enabled_channels
        assert prefs.enabled_categories

    def test_update_validates_channels(self):
        user = UserFactory()
        prefs = UserPreferencesService.update(user=user, data={"enabled_channels": ["email", "in_app"]})
        assert "email" in prefs.enabled_channels
        assert "sms" not in prefs.enabled_channels

    def test_update_rejects_unknown_channel(self):
        user = UserFactory()
        from apps.accounts.exceptions import ValidationError
        with pytest.raises(ValidationError):
            UserPreferencesService.update(user=user, data={"enabled_channels": ["pigeon"]})

    def test_reset_restores_defaults(self):
        user = UserFactory()
        UserPreferencesService.update(user=user, data={"theme": "light", "marketing_opt_in": True})
        prefs = UserPreferencesService.reset_to_defaults(user=user)
        assert prefs.theme == "system"
        assert prefs.marketing_opt_in is False