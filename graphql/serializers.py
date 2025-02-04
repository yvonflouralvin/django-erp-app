from rest_framework import serializers
from django.core.exceptions import FieldDoesNotExist

class DynamicSerializer(serializers.ModelSerializer):
    """
    Un serializer dynamique qui adapte ses champs au modèle fourni et permet de spécifier des champs personnalisés.
    """
    class Meta:
        model = None
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        # Récupérer le modèle et les champs dynamiques
        model = kwargs.pop('model', None)
        fields = kwargs.pop('fields', None)
        super().__init__(*args, **kwargs)

        if model:
            self.Meta.model = model

        # Appliquer les champs dynamiques si spécifiés
        if fields:
            self.fields = self._build_dynamic_fields(fields, model)

    def _build_dynamic_fields(self, fields, model):
        """
        Construit les champs du serializer en fonction des relations spécifiées.
        """
        dynamic_fields = {}

        for field_name, field_path in fields.items():
            parts = field_path.split('.')
            current_model = model

            for i, part in enumerate(parts):
                try:
                    field = current_model._meta.get_field(part)
                    if i == len(parts) - 1:  # Dernier élément, champ simple
                        dynamic_fields[field_name] = serializers.CharField(source='.'.join(parts))
                    else:  # Relation, continuer à descendre
                        current_model = field.related_model
                except FieldDoesNotExist:
                    raise serializers.ValidationError({field_name: f"Le champ ou la relation '{part}' n'existe pas."})

        return dynamic_fields