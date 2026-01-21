from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.exceptions import AuthenticationFailed
import importlib


class Paginator(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({
            'total_pages': self.page.paginator.num_pages,
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })


def get_db_name(request):
    host = request.get_host().split(':')[0]
    return host.replace('.', '_')


def call_function_by_name(function_path, *args, **kwargs):
    try:
        module_name, function_name = function_path.rsplit('.', 1)
        module = importlib.import_module(module_name)
        function = getattr(module, function_name)
        return function(*args, **kwargs)
    except (ImportError, AttributeError) as e:
        raise ImportError(f"Impossible de trouver la fonction '{function_path}': {e}")
    except Exception as e:
        raise RuntimeError(f"Erreur lors de l'appel de la fonction '{function_path}': {e}")