from rest_framework import status
from rest_framework.response import Response

__all__ = ["success_response", "created_response", "no_content_response", "paginated_response"]


def _envelope(*, data=None, meta=None):
    payload = {"data": data if data is not None else {}}
    if meta is not None:
        payload["meta"] = meta
    return payload


def success_response(*, data=None, meta=None, status_code=status.HTTP_200_OK):
    return Response(_envelope(data=data, meta=meta), status=status_code)


def created_response(*, data=None, meta=None):
    return success_response(data=data, meta=meta, status_code=status.HTTP_201_CREATED)


def no_content_response(*, meta=None):
    return Response(_envelope(data=None, meta=meta), status=status.HTTP_204_NO_CONTENT)


def paginated_response(*, paginator, data, meta=None):
    payload_meta = {
        "count": paginator.page.paginator.count,
        "page": paginator.page.number,
        "page_size": paginator.get_page_size(paginator.request),
        "num_pages": paginator.page.paginator.num_pages,
        "next": paginator.get_next_link(),
        "previous": paginator.get_previous_link(),
    }
    if meta is not None:
        payload_meta.update(meta)
    return success_response(data=data, meta=payload_meta)