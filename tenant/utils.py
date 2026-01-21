from graphql.helpers.db_graph_query import GraphQL
import os
from django.db import connections, transaction
from .models import *
from core.models import User
from django.conf import settings

graphql = GraphQL()

def get_tenants1():
    tenants, total_rows, total_pages = graphql.select_from_table_depth({
        "table_name": "tenant_tenant"
    })
    return tenants

def get_tenants():
    tenants, total_rows, total_pages = graphql.select_from_table_depth({
        "table_name": "tenant_tenant"
    })
    tenant_databases = {}
    for tenant in tenants: 
        tenant_databases[f'{tenant["user"]}'] = {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME':  tenant["user"],
            'USER': os.environ["POSTGRES_USER"],
            'PASSWORD': os.environ["POSTGRES_PASSWORD"],
            'HOST': os.environ["POSTGRES_HOST"],
            'PORT': os.environ["POSTGRES_PORT"],
            "ATOMIC_REQUESTS": True,
            "OPTIONS": {},
            "TIME_ZONE": None,
            "AUTOCOMMIT": True,
            "CONN_MAX_AGE": 0,
            "CONN_HEALTH_CHECKS": False,
            "TEST": {'CHARSET': None, 'COLLATION': None, 'MIGRATE': True, 'MIRROR': None, 'NAME': None}
        }
    return tenant_databases

def get_tenant(host):
    return get_tenants().get(host)


def create_tenant(args):
    # create database {db_name} template tenant_template_database owner postgres
    # Create the database and user, and grant permissions
    with connections['default'].cursor() as cursor:
        try:
            cursor.execute(f"CREATE DATABASE {args['db_name']} TEMPLATE tenant_template_database owner postgres")

            # Save the tenant
            tenant = Tenant(
                domain=args['tenant_infos']['domain'],
                email=args['tenant_infos']['email'],
                engine=args['tenant_infos']['engine'],
                name=args['tenant_infos']['name'],
                user=args['tenant_infos']['user'],
                password=args['tenant_infos']['password'],
                host=args['tenant_infos']['host'],
                port=args['tenant_infos']['port']
            )
            tenant.save(using="default")
            
            if args['db_name'] not in settings.DATABASES : 
                settings.DATABASES[args['db_name']] = {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME':  args['db_name'],
                    'USER': os.environ["POSTGRES_USER"],
                    'PASSWORD': os.environ["POSTGRES_PASSWORD"],
                    'HOST': os.environ["POSTGRES_HOST"],
                    'PORT': os.environ["POSTGRES_PORT"],
                    "ATOMIC_REQUESTS": True,
                    "OPTIONS": {},
                    "TIME_ZONE": None,
                    "AUTOCOMMIT": True,
                    "CONN_MAX_AGE": 0,
                    "CONN_HEALTH_CHECKS": False,
                    "TEST": {'CHARSET': None, 'COLLATION': None, 'MIGRATE': True, 'MIRROR': None, 'NAME': None}
                }
                connections.databases[args['db_name']] = {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME':  args['db_name'],
                    'USER': os.environ["POSTGRES_USER"],
                    'PASSWORD': os.environ["POSTGRES_PASSWORD"],
                    'HOST': os.environ["POSTGRES_HOST"],
                    'PORT': os.environ["POSTGRES_PORT"],
                    "ATOMIC_REQUESTS": True,
                    "OPTIONS": {},
                    "TIME_ZONE": None,
                    "AUTOCOMMIT": True,
                    "CONN_MAX_AGE": 0,
                    "CONN_HEALTH_CHECKS": False,
                    "TEST": {'CHARSET': None, 'COLLATION': None, 'MIGRATE': True, 'MIRROR': None, 'NAME': None}
                }

            if tenant.domain not in settings.ALLOWED_HOSTS :
                settings.ALLOWED_HOSTS.append(tenant.domain)


            user_data = {
                'username': args['db_name'],
                'email': tenant.email,
                'password': tenant.password,
            }

            

            # Connect to the tenant's database
            with connections[args['db_name']].cursor() as cursor:
                # Create user in tenant database
                user = User(**user_data)
                user.set_password(tenant.password)
                user.is_superuser = True
                user.save(using=args['db_name'])  # Save the user to the tenant database

        except Exception as e :
            print("Error here !!")
            print(e)
            pass

    return "Database create successfully"
