from django.db import models
import uuid
from core.models import User
from core.models import CoreBaseModel

# Create your models here.

class JobTemplate(CoreBaseModel):
    id = models.CharField(max_length=250, unique=True, primary_key=True)
    description = models.TextField(null=True, blank=True)
    target = models.TextField(null=True, blank=True)

class Job(CoreBaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False) 
    status = models.BooleanField(default=False)
    data = models.JSONField(default=dict)
    create_at = models.DateTimeField(null=True, blank=True)
    close_at = models.DateTimeField(null=True, blank=True)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    task = models.ForeignKey(JobTemplate, null=False, on_delete=models.CASCADE)
    results = models.JSONField(null=True, blank=True, default=dict)