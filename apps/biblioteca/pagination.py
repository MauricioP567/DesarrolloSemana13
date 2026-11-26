# pagination.py
from rest_framework.pagination import PageNumberPagination, LimitOffsetPagination

class LibroPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100

class PrestamoLimitPagination(LimitOffsetPagination):
    default_limit = 20
    max_limit = 100