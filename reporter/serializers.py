from rest_framework import serializers
from .models import *

class ReporterTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReporterTemplate
        fields = ('name', 'application')

class ReportTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportTask
        fields = ('id', 'reporter_template', 'status', 'data')