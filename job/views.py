from django.shortcuts import render
from core.utils import get_db_name
from .models import Job
from .serializers import JobSerializer
from core.utils import Paginator
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404
import uuid
from core.models import User
from .utils import run_job


# Create your views here.

class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    pagination_class = Paginator

    def create(self, request):

        _uuid =  f'{uuid.uuid1()}' 
        data = request.data.get("data", {})

        result = request.data 

        user: User = request.user

        job = Job()
        job.user = user
        job.data = data 
        job.save()
        run_job.delay(f'{job.id}', get_db_name(request))
        return Response(JobSerializer(job).data)