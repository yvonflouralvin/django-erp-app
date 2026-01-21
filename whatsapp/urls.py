from django.urls import path 
from .views import *

urlpatterns = [
    # path('user/details/', UserDetailView.as_view(), name='user_details'),
    # path("task-status/<task_id>", task_status, name="core-task-status" ),
    # path('dynamic/<str:viewset_name>/', DynamicViewSetProxy.as_view(), name='dynamic-viewset'),
    path('', webhooks_subscribe, name='webhooks_subscribe')
]

