from apps.accounts.consumers.notifications import NotificationConsumer
from apps.accounts.consumers.sessions import SessionStateConsumer


def get_asgi_application():
    from apps.accounts.consumers.routing import application
    return application


__all__ = [
    "NotificationConsumer",
    "SessionStateConsumer",
    "get_asgi_application",
]