from django.db.models import Q

from apps.accounts.querysets.base import SoftDeleteQuerySet


class UserProfileQuerySet(SoftDeleteQuerySet):
    def by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def by_user_id(self, user_id):
        if user_id is None:
            return self.none()
        return self.filter(user_id=user_id)

    def by_phone(self, phone):
        if not phone:
            return self.none()
        return self.filter(phone_number=phone)

    def with_avatar(self):
        return self.exclude(avatar="").exclude(avatar__isnull=True)

    def without_avatar(self):
        return self.filter(Q(avatar="") | Q(avatar__isnull=True))

    def by_department(self, department):
        if not department:
            return self.none()
        return self.filter(department__iexact=department)

    def by_job_title(self, job_title):
        if not job_title:
            return self.none()
        return self.filter(job_title__iexact=job_title)

    def with_user(self):
        return self.select_related("user")