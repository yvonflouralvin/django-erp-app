from graphql.helpers.db_graph_query import GraphQL
import subprocess
import json
from django.utils import timezone
from tenant.models import Application  # Assurez-vous de bien utiliser le nom de votre app
import os
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from reporter.models import ReporterTemplate
from job.models import JobTemplate
from core.models import FormView

gql = GraphQL()
def run_django_migrations(database_name):
    try:
        # Appelle la commande 'python manage.py migrate --database=<database_name>'
        result = subprocess.run(['python', 'manage.py', 'migrate', '--database', database_name], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print(f"Migrations exécutées avec succès sur la base de données '{database_name}'.")
        #print(result.stdout)  # Affiche la sortie de la commande
    except subprocess.CalledProcessError as e:
        print(f"Erreur lors de l'exécution des migrations sur la base de données '{database_name}'.")
        print(e.stderr)  # Affiche l'erreur si la commande échoue


ADDONS_FOLDER_PATH = '/addons'  # Remplacez par le chemin réel de votre dossier 'addons'
 # Remplacez par le nom de votre base de données spécifique

def process_manifest_for(folder_path, folder_name, db_name):
    
    # Vérifier si c'est un dossier
    if os.path.isdir(folder_path):
        manifest_path = os.path.join(folder_path, 'manifest.json')
    
        
    # Vérifier si le fichier 'manifest.json' existe dans le sous-dossier
    if os.path.exists(manifest_path):
        try:
            # Ouvrir et lire le fichier 'manifest.json'
            with open(manifest_path, 'r', encoding='utf-8') as manifest_file:
                manifest_data = json.load(manifest_file)
                
                # Récupérer les informations nécessaires depuis 'manifest.json'
                name = manifest_data.get('name', folder_name)  # Utiliser le nom du dossier si 'name' n'existe pas
                description = manifest_data.get('description', '')
                
                # Enregistrer ou mettre à jour l'application dans la base de données spécifique
                app, created = Application.objects.using(db_name).update_or_create(
                    id=folder_name,  # Utiliser le nom du dossier comme ID
                    defaults={
                        'name': name,
                        'description': description,
                        # 'statut': False,  # Peut être mis à jour selon les besoins
                        'created_at': timezone.now()
                    }
                )
                roles = manifest_data.get('roles', [])
                forms = manifest_data.get('forms', [])
                restrict_tenant = manifest_data.get('restrict-tenant', [])
                jobs = manifest_data.get('jobs', [])

                # for rule in roles :
                    
                app.roles = roles
                app.restrict_tenant = restrict_tenant

                app.save()

                # Enregistrement des rapports 
                reports_template_folder = os.path.join(folder_path, 'reports', 'templates')
                if os.path.exists(reports_template_folder):
                    reports_templates = os.listdir(reports_template_folder)
                    for template_name in reports_templates:
                        try:
                            print("Template Name :", template_name)
                            # Open the file in read mode ('r')
                            with open(os.path.join(reports_template_folder, template_name), 'r') as file:
                                content = file.read()  # Read the entire file content
                            #print(content)

                            reporter = ReporterTemplate.objects.using(db_name).filter(name=str(template_name).replace(".html", ""), application=app)
                            if not reporter.exists():
                                reporter = ReporterTemplate.objects.using(db_name).create(name=str(template_name).replace(".html", ""), application=app)
                            else: 
                                reporter = reporter.first()
                            reporter.content = content
                            reporter.save()
                        except Exception as e :
                            print(e)

                # Enregistrement des roles 
                for role in roles :
                    try:
                        contenttype = ContentType.objects.using(db_name).filter(app_label=folder_name)
                        if contenttype.exists() :
                            contenttype = contenttype.first()
                            #print("Le ContentType : ", contenttype, " ID : ", contenttype.id)
                            permission = Permission.objects.using(db_name).filter(codename= role["id"])
                            if not permission.exists():
                                permission = Permission()
                            else : 
                                permission = permission.first()
                            permission.codename = role["id"]
                            permission.name = role["name"]
                            permission.content_type = contenttype
                            permission.save()
                            print(f'Role : {role["name"]} -> saved')
                    except Exception as e :
                        print(e)

                for job in jobs :
                    try:
                        job_template, created = JobTemplate.objects.using(db_name).update_or_create(
                            id = job["id"],
                            description = job["description"],
                            target = job["target"]
                        )
                        job_template.save()
                        print(f'Job Template : {job_template.id} saved for : {db_name} ')
                        pass
                    except Exception as e:
                        print(e)
                        pass

                for form_row in forms :
                    try:
                        form, created = FormView.objects.using(db_name).update_or_create(
                            id = form_row["id"],
                            defaults={
                                "description": form_row["description"],
                                "controller": form_row["controller"],
                                "ui": form_row["ui"],
                                "addon":folder_name,
                                "dashboardLayouting": form_row['dashboardLayouting']
                            }
                        ) 
                        form.save()
                        print(f'FormView : {form.id} saved for : {db_name} ')
                        pass
                    except Exception as e:
                        print(e)
                        pass

                print(f"Application '{name}' enregistrée avec succès dans la base de données '{db_name}'.")
        except Exception as e:
            print(f"Erreur lors du traitement de {manifest_path}: {e}")

def scan_and_store_addons(db_name = 'default' ):
    # Parcourir tous les sous-dossiers dans le dossier 'addons'
    addons_folder = os.listdir(ADDONS_FOLDER_PATH)
    Application.objects.using(db_name).exclude(id__in=addons_folder).delete()
    for folder_name in addons_folder:
        folder_path = os.path.join(ADDONS_FOLDER_PATH, folder_name)
        process_manifest_for(folder_path, folder_name, db_name)
    process_manifest_for("/app/core", "core", db_name)
        
        


def runs():
    tenants, total_rows, total_pages = gql.select_from_table_depth({"table_name": "tenant_tenant"})
    tenants.append({
        "user": "default",
    })
    run_django_migrations('tenant_template_database') 
    scan_and_store_addons('tenant_template_database') 
    for tenant in tenants:
        print(f"Tenant: {tenant['user']}")
        run_django_migrations(tenant['user']) 
        scan_and_store_addons(tenant['user']) 