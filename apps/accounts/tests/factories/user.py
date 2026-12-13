import factory
from factory.django import DjangoModelFactory

from apps.accounts.constants import UserStatus, UserType
from apps.accounts.models import User


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("email",)

    email = factory.Sequence(lambda n: f"accounts-user{n}@test.local")
    username = factory.Sequence(lambda n: f"accounts_user_{n}")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    user_type = UserType.TENANT
    status = UserStatus.ACTIVE
    is_active = True
    is_email_verified = True
    timezone = "Africa/Nairobi"
    locale = "en"

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        password = kwargs.pop("password", None)
        user = model_class(*args, **kwargs)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user