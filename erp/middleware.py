# middleware.py
from django.db import connections
from django.conf import settings
import os
from graphql.helpers.db_graph_query import GraphQL
import threading
from channels.auth import AuthMiddlewareStack
from channels.db import database_sync_to_async 
from django.contrib.auth import get_user_model 
import json
from rest_framework.authentication import TokenAuthentication, SessionAuthentication
from rest_framework.exceptions import AuthenticationFailed   
from django.http import HttpResponseNotFound

# from app.core.utils import make_get_request_with_bearer
import requests

from utils import normalize_host


def make_get_request_with_bearer(url: str, token: str, params: dict = None) -> dict:
    """
    Effectue une requête HTTP GET avec un en-tête Authorization Bearer.

    Args:
        url (str): L'URL de la requête.
        token (str): Le token Bearer pour l'authentification.
        params (dict, optional): Les paramètres de requête (query string). Par défaut None.

    Returns:
        dict: La réponse JSON de la requête si elle réussit.

    Raises:
        Exception: Si la requête échoue ou si la réponse n'est pas JSON.
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()  # Lève une exception pour les codes d'erreur HTTP
        return response.json()  # Retourne le JSON si la réponse est au format JSON
    except requests.exceptions.RequestException as e:
        raise Exception(f"Erreur lors de la requête GET : {e}")
    except ValueError:
        raise Exception("La réponse n'est pas au format JSON.")

graphql = GraphQL()

_thread_locals = threading.local()

def get_current_request():
    return getattr(_thread_locals, 'request', None)



def get_cookie(arr):
    """
    Cette fonction prend une liste de tuples et retourne la valeur associée à la clé 'cookie' si elle existe.
    Si la clé 'cookie' n'est pas présente, elle retourne None.
    
    :param arr: Liste de tuples, où chaque tuple contient une paire clé-valeur.
    :return: La valeur du cookie (sous forme de chaîne décodée) ou None si la clé n'est pas trouvée.
    """
    # Recherche du tuple avec la clé 'cookie'
    for item in arr:
        if item[0] == b'cookie':
            # Retourne la valeur du cookie après l'avoir décodée en chaîne
            return item[1].decode('utf-8')
    
    # Si aucun cookie n'est trouvé, retourne None
    return None

def extract_key_from_cookie(cookie, key):
    """
    Extrait la valeur associée à une clé donnée dans une chaîne de cookie.

    :param cookie: Chaîne de cookie
    :param key: Clé à rechercher
    :return: La valeur de la clé ou None si elle n'existe pas
    """
    cookies = cookie.split('; ')
    for item in cookies:
        if item.startswith(key + '='):
            return item[len(key) + 1:]
    return None

class WebSocketAuthentification:
    """
    Custom middleware that authenticates WebSocket users using Django's authentication system.
    It checks the `Authorization` cookie for a token to authenticate the user.
    """

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        # Authenticate the user
        user = await self.get_user_from_cookie(scope)
        scope['user'] = user
        return await self.inner(scope, receive, send)  # Corrected line

    @database_sync_to_async
    def get_user_from_cookie(self, scope):
        """Authenticate user based on the `Authorization` cookie."""
        try:
            auth_token = extract_key_from_cookie(get_cookie(scope.get('headers', [])), "Authorization")
            hostname = extract_key_from_cookie(get_cookie(scope.get('headers', [])), "hostname")
            payload = make_get_request_with_bearer(f'https://{hostname}/api/apps/auth/details/', auth_token)
            print(payload)
            return payload
        except Exception as e:
            pass
        return None

   
""""

Make sure to include your middleware in the MIDDLEWARE list in settings.py.
MIDDLEWARE = [
    # ...
    'your_app.middleware.TenantMiddleware',
    # ...
]


Handle Migrations

python manage.py migrate --database=tenant1_db
python manage.py migrate --database=tenant2_db
"""

class DomainMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _thread_locals.request = request
        response = self.get_response(request)
        return response


# class DynamicAllowHostMiddleware:

    
#     def __init__(self, get_response):
#         self.get_response = get_response

#         # Charger les routes autorisées depuis la variable d'environnement
#         self.allowed_routes = os.getenv('ALLOWED_ROUTES', '').split(',')

#     def __call__(self, request):

#         # Si la route est dans les routes autorisées, on passe directement la requête sans vérification
#         if any(request.path.startswith(route) for route in self.allowed_routes):
#             return self.get_response(request)

#         graphql = GraphQL()
#         tenants, total_rows, total_pages = graphql.select_from_table_depth({
#             "table_name": "tenant_tenant",
#             "condition": "domain = %s",
#             "params": [str(request.get_host()).split(":")[0]]
#         })

#         if len(tenants) <= 0 :
#             return HttpResponseNotFound("Page not found")
        
#         return self.get_response(request)
    

class AuthRouter:
    """
    Database router basé sur la variable d'environnement :
    DB_TENANT_<HOST_NORMALISÉ>=<DB_NAME>
    """

    ENV_PREFIX = "DB_TENANT_"

    def _get_db_from_request(self):
        request = get_current_request()
        if request is None:
            return None

        host = request.get_host().split(":")[0]

        # Bypass ERP central
        if os.getenv("ERP_STACK_HOST") == host:
            return None

        normalized_host = normalize_host(host)
        env_key = f"{self.ENV_PREFIX}{normalized_host}"

        db_name = os.getenv(env_key)

        if not db_name:
            return None  # fallback default

        if db_name not in settings.DATABASES:
            return None  # sécurité

        print("DB_NAME : ",db_name)

        return db_name

    def db_for_read(self, model, **hints):
        return self._get_db_from_request()

    def db_for_write(self, model, **hints):
        return self._get_db_from_request()

    def allow_relation(self, obj1, obj2, **hints):
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return True



# class AuthRouter:
    """
    A router to control all database operations on models in the
    auth and contenttypes applications.
    """

    def db_for_read(self, model, **hints):
        """
        Attempts to read auth and contenttypes models go to auth_db.
        """
        # if model._meta.app_label in self.route_app_labels:
        #     return "auth_db"
        # print(hints)

        request = get_current_request()
        if request == None :
            return None
        if os.environ.get("ERP_STACK_HOST") == request.get_host().split(':')[0] :
            return None
        
        
        host = request.get_host().split(':')[0]
        host = host.replace('.', '_')

        if host in settings.DATABASES.keys():
            return host
        
        return None 

    def db_for_write(self, model, **hints):
        """
        Attempts to write auth and contenttypes models go to auth_db.
        """
        # if model._meta.app_label in self.route_app_labels:
        #     return "auth_db"
        # print(hints)

        request = get_current_request()
        if request == None :
            return None
        if os.environ.get("ERP_STACK_HOST") == request.get_host().split(':')[0] :
            return None
        
        host = request.get_host().split(':')[0]
        host = host.replace('.', '_')

        if host in settings.DATABASES.keys():
            return host

        return None

    def allow_relation(self, obj1, obj2, **hints):
        """
        Allow relations if a model in the auth or contenttypes apps is
        involved.
        """
        # if (
        #     obj1._meta.app_label in self.route_app_labels
        #     or obj2._meta.app_label in self.route_app_labels
        # ):
        #     return True
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Make sure the auth and contenttypes apps only appear in the
        'auth_db' database.
        """
        # if app_label in self.route_app_labels:
        #     return db == "auth_db"
        return True