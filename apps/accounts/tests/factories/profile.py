import factory
from factory.django import DjangoModelFactory

from apps.accounts.models import UserProfile
from apps.accounts.services.profile import UserProfileService
from .user import UserFactory


class UserProfileFactory(DjangoModelFactory):
    class Meta:
        model = UserProfile

    user = factory.SubFactory(UserFactory)
    display_name = factory.Faker("name")
    bio = factory.Faker("sentence")
    job_title = "Software Engineer"
    department = "Engineering"
    company_name = "StockFlow"
    country = "Kenya"

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        user = kwargs.pop("user")
        UserProfileService.get_or_create(user=user)
        return UserProfileService.update(user=user, data=kwargs, updated_by=user)