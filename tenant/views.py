from rest_framework import status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import connections, transaction
from django.core.management import call_command
from .models import Tenant
from django.conf import settings
import subprocess
from .models import Application
from .serializers import ApplicationSerializer
from rest_framework.exceptions import NotFound

import psycopg2
from psycopg2 import sql
import os
from job.utils import job

from graphql.helpers.db_graph_query import GraphQL
graphql = GraphQL()

from core.models import User


import tenant.utils as utl

from django.contrib.auth import get_user_model
User = get_user_model()


# Connexion à la base de données
def create_connection(dbname, user, password, host, port):
    return psycopg2.connect(
        dbname=dbname,
        user=user,
        password=password,
        host=host,
        port=port
    )

# Créer une nouvelle base de données cible
def create_target_database(conn, target_db_name):
    cursor = conn.cursor()
    cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(target_db_name)))
    conn.commit()

# Copier le schéma (tables, vues, contraintes, etc.) d'une base à une autre
def copy_schema(source_conn, target_conn):
    source_cursor = source_conn.cursor()
    target_cursor = target_conn.cursor()

    # Récupérer toutes les tables dans la base source
    source_cursor.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public';
    """)
    tables = source_cursor.fetchall()

    # Recréer les tables dans la base cible
    for table in tables:
        table_name = table[0]

        # Récupérer la définition de la table dans la base source
        source_cursor.execute(sql.SQL("""
            SELECT pg_catalog.pg_get_tabledef(oid)
            FROM pg_catalog.pg_class
            WHERE relname = %s;
        """), [table_name])

        create_table_sql = source_cursor.fetchone()[0]

        # Appliquer la définition de la table dans la base cible
        target_cursor.execute(create_table_sql)

    # Copier les vues (si elles existent)
    source_cursor.execute("""
        SELECT table_name FROM information_schema.views
        WHERE table_schema = 'public';
    """)
    views = source_cursor.fetchall()

    for view in views:
        view_name = view[0]

        # Récupérer la définition de la vue
        source_cursor.execute(sql.SQL("""
            SELECT definition FROM pg_views
            WHERE viewname = %s;
        """), [view_name])

        create_view_sql = source_cursor.fetchone()[0]

        # Créer la vue dans la base cible
        target_cursor.execute(create_view_sql)

    # Appliquer les contraintes et les indices (similaire aux tables et vues)
    source_cursor.execute("""
        SELECT constraint_name, table_name
        FROM information_schema.table_constraints
        WHERE constraint_schema = 'public';
    """)
    constraints = source_cursor.fetchall()

    for constraint in constraints:
        constraint_name = constraint[0]
        table_name = constraint[1]

        # Recréer les contraintes dans la base cible
        source_cursor.execute(sql.SQL("""
            SELECT pg_catalog.pg_get_constraintdef(oid)
            FROM pg_catalog.pg_constraint
            WHERE conname = %s;
        """), [constraint_name])

        create_constraint_sql = source_cursor.fetchone()[0]

        target_cursor.execute(create_constraint_sql)

    # Appliquer les indices (si nécessaires)
    source_cursor.execute("""
        SELECT indexname, indexdef
        FROM pg_indexes
        WHERE schemaname = 'public';
    """)
    indexes = source_cursor.fetchall()

    for index in indexes:
        index_name = index[0]
        index_definition = index[1]

        # Appliquer l'index dans la base cible
        target_cursor.execute(index_definition)

    # Valider les changements dans la base cible
    target_conn.commit()

class CreateTenantAPIView(APIView):

    authentication_classes = []  # Disable authentication
    permission_classes = []  # Allow all permissions

    def post(self, request):

        # Extract data from request
        domain = request.data.get('domain')
        email = request.data.get('email')
        engine = "django.db.backends.postgresql" #request.data.get('engine')
        name = request.data.get('name')
        user =  domain.replace('.', '_')  #request.data.get('domain') #request.data.get('user')
        password = request.data.get('password')
        host = os.environ.get("POSTGRES_HOST") #request.data.get('host')
        port = os.environ.get("POSTGRES_PORT") #request.data.get('port')

        try:
            job({
                "id" : "tenant_creation",
                # "username" : user.username,
                "db_name": domain.replace('.', '_'),
                "db": "default",
                "tenant_infos": {         
                    "domain":domain,
                    "email":email,
                    "engine":engine,
                    "name":name,
                    "user":user,
                    "password":password,
                    "host":host,
                    "port":port
                }
            })


            # Create a new database for the tenant
            # self.create_tenant_database(tenant)

            # # Apply migrations to the new database
            # # self.apply_migrations(tenant)

            # # Create a user in the tenant database
            # self.create_user_in_tenant(tenant)

            return Response({'status': 'success', 'message': 'Tenant and user created successfully.'}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({'status': 'error', 'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def create_tenant_database(self, tenant):
        db_name = tenant.domain.replace('.', '_')  # Replace dots for database names
        db_user = tenant.user  # Use tenant's user for the database
        db_password = tenant.password  # Use tenant's password for the database

        # Create the database and user, and grant permissions
        with connections['default'].cursor() as cursor:
            cursor.execute(f"CREATE DATABASE {db_name};")
        

    def apply_migrations(self, tenant):
        db_name = tenant.domain.replace('.', '_')
        connection_alias = f'{db_name}'
        if connection_alias not in settings.DATABASES:
            settings.DATABASES[connection_alias] = settings.DATABASES['default']
            settings.DATABASES[connection_alias]["NAME"] = db_name
        try:
            command = [
                'python', 'manage.py', 'migrate',
                '--database', tenant.user
            ]
            # Adjust the command to include the project path
            command = ' '.join(command)

            # Run the command
            subprocess.run(command, shell=True, check=True)

        except subprocess.CalledProcessError as e:
            raise Exception(f"Migration failed: {e}")

    def create_user_in_tenant(self, tenant):
        db_name = tenant.domain.replace('.', '_')
        user_data = {
            'username': db_name,
            'email': tenant.email,
            'password': tenant.password,
        }

        # Connect to the tenant's database
        with connections[db_name].cursor() as cursor:
            # Create user in tenant database
            user = User(**user_data)
            user.set_password(tenant.password)
            user.is_superuser = True
            user.save(using=db_name)  # Save the user to the tenant database


class ApplicationViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour gérer les applications.
    Permet les actions CRUD : list, create, retrieve, update, destroy.
    """
    queryset = Application.objects.all()  # Récupère toutes les applications
    serializer_class = ApplicationSerializer  # Utilise le serializer pour Application
    # Ajout d'un filtre sur tenant si nécessaire
    # Si tu veux filtrer les applications par tenant, tu peux ajouter un filter_queryset

    def create(self, request, *args, **kwargs):
        raise NotFound("La création de nouvelles applications n'est pas autorisée.")

    def update(self, request, *args, **kwargs):
        raise NotFound("La mise à jour des applications n'est pas autorisée.")

    def partial_update(self, request, *args, **kwargs):
        raise NotFound("La mise à jour partielle des applications n'est pas autorisée.")

    def destroy(self, request, *args, **kwargs):
        raise NotFound("La suppression des applications n'est pas autorisée.")
    
    def get_queryset(self):

        queryset = self.queryset
        

        # tenant = self.request.query_params.get('tenant', None)
        statut = self.request.query_params.get('statut', None)

        # Récupérer le host de la requête en cours
        # request_host = self.request.get_host()  # Le host de la requête (domaine + port)

        # utl.get_tenant(self.req)
        # Récupérer le nom de la base de données actuelle
        # current_db = utl.get_tenant(request_host)

        # Filtrage supplémentaire en fonction du champ restrict_tenant
        # queryset = queryset.filter(restrict_tenant__contains=[request_host.replace('.', '_')])

        # Filtrer par statut si passé (true/false)
        if statut is not None:
            # Convertir le statut en booléen (il peut être envoyé sous forme de chaîne "true"/"false")
            if statut.lower() == 'true':
                queryset = queryset.filter(statut=True)
            elif statut.lower() == 'false':
                queryset = queryset.filter(statut=False)

        return queryset