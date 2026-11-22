from contextlib import contextmanager

from .public import PUBLIC_SCHEMA_NAME


_current_schema = None


def current_schema():
    return _current_schema or PUBLIC_SCHEMA_NAME


@contextmanager
def schema_context(schema_name):
    global _current_schema
    previous = _current_schema
    _current_schema = schema_name
    try:
        yield
    finally:
        _current_schema = previous