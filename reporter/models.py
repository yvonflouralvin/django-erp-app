from django.db import models
from tenant.models import Application
import uuid

# Create your models here.



class ReporterTemplate(models.Model):
    name = models.CharField(max_length=1000, primary_key=True) 
    content = models.TextField()
    application = models.ForeignKey(Application, on_delete=models.CASCADE)

class ReportTask(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reporter_template = models.ForeignKey(ReporterTemplate, on_delete=models.CASCADE)
    status = models.BooleanField(default=True)
    data = models.JSONField(default=())
    