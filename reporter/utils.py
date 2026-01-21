from weasyprint import HTML
from slugify import slugify
from celery import shared_task
import time
import re

from reporter.models import ReporterTemplate, ReportTask
from core.tasks import send_job_answer
import core.utils as cutl

def extraire_parties(chaine):
    """
    Extrait toutes les parties d'une chaîne de caractères qui sont encadrées par
    {{call}} et {{endcall}}, et les retourne dans une liste.

    Args:
    chaine (str): La chaîne de caractères à analyser.

    Returns:
    list: Une liste contenant toutes les parties extraites.
    """
    # Expression régulière pour extraire les parties entre {{call}} et {{endcall}}
    pattern = r'{{call}}(.*?){{endcall}}'

    # Utiliser findall pour récupérer toutes les occurrences
    resultats = re.findall(pattern, chaine)

    return resultats

def extraire_datas(chaine):
    """
    Extrait toutes les parties d'une chaîne de caractères qui sont encadrées par
    {{call}} et {{endcall}}, et les retourne dans une liste.

    Args:
    chaine (str): La chaîne de caractères à analyser.

    Returns:
    list: Une liste contenant toutes les parties extraites.
    """
    # Expression régulière pour extraire les parties entre {{call}} et {{endcall}}
    pattern = r'{{datas}}(.*?){{enddatas}}'

    # Utiliser findall pour récupérer toutes les occurrences
    resultats = re.findall(pattern, chaine)

    return resultats

def remplacer_blocs_for(chaine, task, db_name):
    """
    Remplace les blocs {{for ... as ...}} ... {{endfor}} par le contenu généré
    dynamiquement en appelant la fonction spécifiée.

    Args:
    chaine (str): La chaîne de caractères contenant les blocs.

    Returns:
    str: La chaîne de caractères avec les blocs remplacés.

    ex : 
    {{for erp.utils.ma_fonction as row}}
<div>
<p>{{row.name}}</p>
<p>{{row.last_name}}</p>
</div>
{{endfor}}
    """
    # Expression régulière pour capturer les blocs {{for ... as ...}} ... {{endfor}}
    pattern = r'{{for\s+(.*?)\s+as\s+(.*?)}}(.*?){{endfor}}'

    def remplacer_bloc(match):
        # Extraire les parties du bloc
        nom_fonction = match.group(1)  # La fonction à appeler
        alias = match.group(2)         # L'alias (ex: "row")
        contenu_bloc = match.group(3)  # Le contenu entre les balises
        
        # Appeler la fonction dynamique pour obtenir les données
        tableau = cutl.call_function_by_name(nom_fonction, task, db_name)

        # Générer le contenu HTML pour chaque élément du tableau
        contenu_genere = ""
        for element in tableau:
            contenu_temp = contenu_bloc
            for cle, valeur in element.items():
                # Remplacer les variables comme {{row.name}} par leurs valeurs
                contenu_temp = contenu_temp.replace(f"{{{{{alias}.{cle}}}}}", str(valeur))
            contenu_genere += contenu_temp

        return contenu_genere

    # Remplacer tous les blocs par le contenu généré
    return re.sub(pattern, remplacer_bloc, chaine, flags=re.DOTALL)

@shared_task()
def generate_report(task_id, db_name):
    print("TaskID : >>>>>> ", task_id, " <<<<<<<")
    task = ReportTask.objects.using(db_name).get(id = task_id)
    print("Task Data >>>>> ", task.data)
    try:
        if task is None :
            send_job_answer(
                task.data['username'], 
                task_id, 
                {   
                    "status":"failed"
                }
            )
            return None
        template = task.reporter_template
        template_str = ''   
        template_str = template.content
        for key, value in task.data.items():
            template_str = template_str.replace("{{"+key+"}}", str(value))

        # Extraction des données via appel d'une fonction
        function_datas = extraire_datas(template_str)
        if function_datas is not None and len(function_datas) > 0 :
            for function_data in function_datas : 
                datas = cutl.call_function_by_name(function_data, task, db_name)
                for key, value in datas.items():
                    template_str = template_str.replace("{{"+key+"}}", str(value))
                template_str = template_str.replace("{{datas}}"+function_data+"{{enddatas}}", "")
    
        # Extration des valeurs unique  via appel de fonction
        function_to_calls = extraire_parties(template_str)
        for function_to_call in function_to_calls:
            template_str = template_str.replace("{{call}}"+function_to_call+"{{endcall}}", str(cutl.call_function_by_name(function_to_call, task, db_name)))
        template_str = remplacer_blocs_for(template_str, task, db_name)
        html = HTML(string=template_str).write_pdf(target=f"/addons/{template.application.id}/reports/out/{slugify(task.data['out'])}.pdf")
        send_job_answer(
            task.data['username'], 
            task_id, 
            {   
                "status":"success",
                "jobId": task_id
            }
        )
        return True
    except Exception as e:
        print(e)
        send_job_answer(
            task.data['username'], 
            task_id, 
            {   
                "status":"failed",
                "error": f'{e}'
            }
        )
