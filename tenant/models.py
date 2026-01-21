from django.db import models
import uuid
from core.models import CoreBaseModel


# Create your models here.


class Tenant(CoreBaseModel):
    domain  = models.CharField(max_length=1000, primary_key=True)
    email = models.EmailField()

    engine = models.CharField(max_length=1000)
    name = models.CharField(max_length=1000)
    user = models.CharField(max_length=1000)
    password = models.CharField(max_length=1000)
    host = models.CharField(max_length=1000)
    port = models.CharField(max_length=1000)

    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)


class Application(CoreBaseModel):

    id = models.TextField(max_length=1000, primary_key=True, default=uuid.uuid4, editable=False) 
    name = models.CharField(max_length=1000, unique=True)
    description = models.TextField(null=True, blank=True)
    statut = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    roles = models.JSONField(default=dict, null=True, blank=True)
    restrict_tenant = models.JSONField(default=dict, null=True, blank=True)


