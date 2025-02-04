from core.utils import Paginator
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404
from datetime import datetime
from .utils import generate_report
import uuid
from core.utils import get_db_name



from .serializers import *
from .models import *

class ReporterTemplateViewSet(viewsets.ModelViewSet):
    queryset = ReporterTemplate.objects.all()
    serializer_class = ReporterTemplateSerializer
    pagination_class = Paginator


class ReportTaskViewSet(viewsets.ModelViewSet):
    queryset = ReportTask.objects.all()
    serializer_class = ReportTaskSerializer
    pagination_class = Paginator

    def create(self, request):

        _uuid =  f'{uuid.uuid1()}'
        if request.data.get("report", None) is None :
            return Response({"message":"Reporte name not found in params"}, status=404)
        template = get_object_or_404(ReporterTemplate, name=request.data.get("report"))
        datas = request.data.get("datas", {})
        out = request.data.get("out", None )
        if out is None :
            now = datetime.now()
            out = "report-"+now.strftime("%Y%m%d%H%M%S")

        result = request.data
        result["out"] = out

        datas['username'] = request.user.username
        datas['out'] = out

        task = ReportTask()
        task.reporter_template = template
        task.data = datas

        task.save()
        generate_report.delay(f'{task.id}', get_db_name(request))
        return Response({
            "jobId": f'{task.id}'
        })