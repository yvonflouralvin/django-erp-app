"""
URL configuration for erp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib import admin
from django.urls import path, include
from core.views import UserDetailView, RegisterView, OneUserDetailView, RemovePermissionFromUserView, AddPermissionToUserView, UserViewSet, FormViewSet
from tenant.views import CreateTenantAPIView
from graphql.viewsets import GenericViewSet
from django.conf import settings
from django.conf.urls.static import static

from pathlib import Path
import os  
import json

from rest_framework.routers import DefaultRouter

router = DefaultRouter() 

router.register(r'form', FormViewSet, basename='form-viewsert')

urlpatterns = [
    path('admin/', admin.site.urls), 

    path('api/apps/auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/apps/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'), 
    path('api/apps/auth/details/', UserDetailView.as_view(), name='user_details'),
    path('api/apps/auth/details/<id>', OneUserDetailView.as_view(), name='user_details'),
    path('api/apps/auth/me/', UserViewSet.as_view({
        'get': 'me',
        'put': 'me',
    }), name='user-me'),
    path('api/apps/auth/register/', RegisterView.as_view(), name='register'),
    
    path('api/apps/auth/remove-permission-from-user/', RemovePermissionFromUserView.as_view(), name='remove_permission_from_user'),
    path('api/apps/auth/add-permission-to-user/', AddPermissionToUserView.as_view(), name='add_permission_to_user'),

    path('api/apps/core/', include("core.urls")),
    path('api/apps/graphql/', include("graphql.urls")),
    path('api/apps/generic/<str:app>/<str:model>/', GenericViewSet.as_view({'post': 'post'}),name='generic-viewset'),
    path('api/apps/', include(router.urls)),

    path('api/apps/tenant/', include("tenant.urls")),
    # path('api/apps/whatsapp/', include("whatsapp.urls")),
    path('api/apps/reporter/', include("reporter.urls")),
    path("api/", include("django_prometheus.urls")),
    path('api/apps/erp-stack-tenants/', CreateTenantAPIView.as_view(), name='create-tenant'),
    # path('api/apps/form/',FormViewSet.as_view(), name='form-viewsert' )
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Loading Manifest
addons =  os.listdir("/addons")

for index, app in enumerate(addons):
    urlpatterns.insert(index, path(f'api/apps/{app}/', include(f'{app}.urls')))

# urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
