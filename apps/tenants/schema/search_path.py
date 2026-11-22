from .public import PUBLIC_SCHEMA_NAME


def set_search_path(connection, schema_name):
    if schema_name == PUBLIC_SCHEMA_NAME:
        return
    with connection.cursor() as cursor:
        cursor.execute("SET search_path TO %s, public", [schema_name])


def reset_search_path(connection):
    with connection.cursor() as cursor:
        cursor.execute("SET search_path TO public")