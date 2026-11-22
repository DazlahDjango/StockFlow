import logging

from .definitions import DomainEvent

logger = logging.getLogger(__name__)


def publish(event: DomainEvent):
    if not isinstance(event, DomainEvent):
        raise TypeError("publish() expects a DomainEvent instance.")
    logger.info("event.publish", extra={"event_name": event.name, "tenant_id": event.tenant_id, "actor_id": event.actor_id})
    return None