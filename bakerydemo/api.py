from wagtail.api.v2.filters import SearchFilter
from wagtail.api.v2.views import PagesAPIViewSet
from wagtail.api.v2.router import WagtailAPIRouter
from wagtail.images.api.v2.views import ImagesAPIViewSet
from wagtail.documents.api.v2.views import DocumentsAPIViewSet

from .search.legacy import search_pages


class PageSearchFilter(SearchFilter):
    def filter_queryset(self, request, queryset, view):
        results = super().filter_queryset(request, queryset, view)
        return search_pages(request, queryset, request.GET.get('search'),
                            results, request.GET.get('search_operator'))


class BakeryPagesAPIViewSet(PagesAPIViewSet):
    filter_backends = [
        PageSearchFilter if backend is SearchFilter else backend
        for backend in PagesAPIViewSet.filter_backends
    ]

    def find_view(self, request):
        response = super().find_view(request)
        if response.has_header('Location'):
            response['Location'] = response['Location'].removesuffix('?')
        return response


# Create the router. "wagtailapi" is the URL namespace
api_router = WagtailAPIRouter('wagtailapi')

# Add the three endpoints using the "register_endpoint" method.
# The first parameter is the name of the endpoint (eg. pages, images). This
# is used in the URL of the endpoint
# The second parameter is the endpoint class that handles the requests
api_router.register_endpoint('pages', BakeryPagesAPIViewSet)
api_router.register_endpoint('images', ImagesAPIViewSet)
api_router.register_endpoint('documents', DocumentsAPIViewSet)
