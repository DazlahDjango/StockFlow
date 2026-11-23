from apps.accounts.managers.base import SoftDeleteManager
from apps.accounts.querysets.email_verification import EmailVerificationQuerySet


class EmailVerificationManager(SoftDeleteManager.from_queryset(EmailVerificationQuerySet)):
    def pending(self):
        return self.get_queryset().pending()

    def by_user(self, user):
        return self.get_queryset().by_user(user)

    def by_user_id(self, user_id):
        return self.get_queryset().by_user_id(user_id)

    def by_email(self, email):
        return self.get_queryset().by_email(email)

    def by_token_hash(self, token_hash):
        return self.get_queryset().by_token_hash(token_hash)

    def usable(self):
        return self.get_queryset().usable()