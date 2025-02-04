import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "erp.settings")
app = Celery("erp_stack_celery")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()