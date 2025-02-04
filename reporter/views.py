from django.shortcuts import render
# Create your views here.
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
import os
from reporter.models import *
from slugify import slugify


# @login_required
def protected_media(request, taskId):
    """
    Vue pour servir les fichiers protégés uniquement aux utilisateurs authentifiés.
    """
    task = ReportTask.objects.get(id= taskId)
    template = task.reporter_template
    
    file_path = os.path.join('/addons', template.application.id, 'reports', 'out', f'{slugify(task.data['out'])}.pdf')
    if not os.path.exists(file_path):
        raise Http404(f'Fichier non trouvé : . {file_path}')
    
    return FileResponse(open(file_path, 'rb'), as_attachment=True)