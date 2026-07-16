"""Pagination classes for SportX Store API."""
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardResultsPagination(PageNumberPagination):
    """Default pagination: 20 items per page, configurable via query param."""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            'count': self.page.paginator.count,
            'total_pages': self.page.paginator.num_pages,
            'current_page': self.page.number,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data,
        })


class LargeResultsPagination(PageNumberPagination):
    """For endpoints that may return more items (e.g., admin lists)."""
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 200
