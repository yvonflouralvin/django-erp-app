from django.urls import path 
from .views import UserDetailView, task_status

urlpatterns = [
    # path('user/details/', UserDetailView.as_view(), name='user_details'),
    path("task-status/<task_id>", task_status, name="core-task-status" )
]

