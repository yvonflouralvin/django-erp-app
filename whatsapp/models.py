from django.db import models
from core.models import CoreBaseModel
import uuid
# Create your models here.


class WhatsappMessage(CoreBaseModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone = models.CharField(null=True, blank=True, max_length=20)
    type = models.CharField(choices=[
        ('incoming', 'INCOMING'),
        ('outgoing', 'OUTGOING')
    ])
    content = models.JSONField(default=dict)