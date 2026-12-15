"""Legacy SQLite search shared by the public site and v2 page API."""
from django.db import connection
from wagtail.api.v2.utils import get_restricted_collection_ids
from wagtail.images import get_image_model
from wagtail.search.backends import get_search_backend


def search_pages(request, pages, query, results=None, operator=None):
    if results is None:
        results = pages.search(query)
    if connection.vendor != 'sqlite' or not query:
        return results

    # Wagtail 2.16 joined FTS matches by object_id alone. A public image
    # could match a page with the same numeric key. Preserve this behaviour
    # without returning pages outside the caller's original queryset.
    images = get_image_model().objects.exclude(
        collection__in=get_restricted_collection_ids(request)
    )
    matches = get_search_backend().search(query, images, operator=operator)
    ids = {page.pk for page in results}
    ids.update(image.pk for image in matches)
    return pages.filter(pk__in=ids)
