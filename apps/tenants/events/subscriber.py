_SUBSCRIBERS: dict = {}


def subscribe(event_name, handler):
    _SUBSCRIBERS.setdefault(event_name, []).append(handler)


def subscribers_for(event_name):
    return list(_SUBSCRIBERS.get(event_name, []))