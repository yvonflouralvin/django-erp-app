from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .viewsets import *
from .views import protected_media

router = DefaultRouter() 
router.register(r'reporter-template', ReporterTemplateViewSet)
router.register(r'reporter-task', ReportTaskViewSet)


urlpatterns = [
    path('', include(router.urls)),
    path('reports/<taskId>/', protected_media, name='reports-out')
]
