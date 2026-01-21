from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from django.apps import apps
from django.core.exceptions import FieldDoesNotExist
from django.db.models import Q
from core.utils import Paginator
from django.utils import timezone

class GenericViewSet(ViewSet):
    """
    ViewSet générique pour gérer les actions dynamiques 'list' et 'retrieve'.
    """

    def post(self, request, app, model):
        action = request.data.get('action', None)
        fields = request.data.get('fields', {})
        filters = request.data.get('filter', [])
        pagination = request.data.get('pagination', None)

        # Vérification de l'action
        if not action:
            return Response({"error": "L'action est requise."}, status=400)

        # Chargement du modèle
        try:
            model_class = apps.get_model(app_label=app, model_name=model)
        except LookupError:
            return Response({"error": f"Le modèle {model} n'existe pas."}, status=404)

        # Gestion des actions

        # Gestion des actions
        if action == "create":
            fields = request.data.get("fields", {})
            data = {}

            for field, value in fields.items():
                if isinstance(value, dict):  # Si c'est un objet, on le crée
                    try:
                        related_field = model_class._meta.get_field(field)
                        related_model = related_field.related_model
                        related_instance = related_model.objects.create(**value)
                        data[field] = related_instance
                    except Exception as e:
                        return Response({"error": f"Erreur lors de la création du champ relationnel '{field}': {str(e)}"}, status=400)
                else:  # Si c'est une valeur simple (ID ou champ)
                    data[field] = value

             # ✅ Ajouter created_at si manquant
            if "created_at" in [f.name for f in model_class._meta.fields] and "created_at" not in data:
                data["created_at"] = timezone.now()

            try:
                instance = model_class.objects.create(**data)
                # Construire manuellement les données de réponse
                response_data = self._serialize_instance(instance)
                return Response(response_data, status=201)
            except Exception as e:
                return Response({"error": f"Erreur lors de la création: {str(e)}"}, status=400)

        elif action == 'list':
            queryset = model_class.objects.all()

            # Appliquer les filtres dynamiques
            if filters:
                queryset = self._apply_filters(queryset, filters, model_class)

            
            if request.GET.get("page", None) is not None :
                paginator = Paginator()
                paginated_stages = paginator.paginate_queryset(queryset, request)
                data = self._generate_dynamic_data(paginated_stages, model_class, fields)
                return paginator.get_paginated_response(data)
            else:
                data = self._generate_dynamic_data(queryset, model_class, fields)
                return Response(data)

        elif action == 'search':
            queryset = model_class.objects.all()
            value = request.data.get('value')
            # Appliquer la recherche dynamique sur les champs spécifiés
            if filters:
                queryset = self._apply_search(queryset, filters, model_class, value)

            # Récupérer les données avec la recherche appliquée
            data = self._generate_dynamic_data(queryset, model_class, fields)
            return Response(data)

        elif action == 'retrieve':
            pk = request.data.get('id', None)
            if not pk:
                return Response({"error": "Un ID est requis pour l'action 'retrieve'."}, status=400)
            try:
                instance = model_class.objects.get(pk=pk)
                 # Appliquer les filtres dynamiques
                if filters:
                    instance = self._apply_filters(instance, filters, model_class)

                data = self._generate_dynamic_data([instance], model_class, fields)
                return Response(data[0] if data else {})
            except model_class.DoesNotExist:
                return Response({"error": "Objet introuvable."}, status=404)

        else:
            return Response({"error": f"L'action '{action}' n'est pas supportée."}, status=400)

    def _apply_filters(self, queryset, filters, model_class):
        """
        Applique dynamiquement les filtres à la queryset en fonction des critères spécifiés.
        """
        filter_conditions = Q()

        for f in filters:
            field = f.get('field')
            mode = f.get('mode')
            value = f.get('to')

            if not field or not mode or value is None:
                continue

            field_parts = field.split('.')
            if len(field_parts) > 1:
                field_name = field_parts[0]
                related_field = field_parts[1]
                # Appliquer un filtre sur un champ relationnel (e.g. user.name)
                related_model = model_class._meta.get_field(field_name).related_model
                if mode == 'equal':
                    filter_conditions &= Q(**{f"{field_name}__{related_field}": value})
                elif mode == 'like':
                    filter_conditions &= Q(**{f"{field_name}__{related_field}__icontains": value})
            else:
                # Appliquer un filtre simple sur un champ non relationnel (e.g. id)
                if mode == 'equal':
                    filter_conditions &= Q(**{field: value})
                elif mode == 'like':
                    filter_conditions &= Q(**{f"{field}__icontains": value})

        return queryset.filter(filter_conditions)

    def _apply_search(self, queryset, fields, model_class, value):
        """
        Applique dynamiquement une recherche 'like' sur les champs spécifiés dans la liste 'filter'.
        """
        search_conditions = Q()

        for field in fields:
            field_parts = field.split('.')
            if len(field_parts) > 1:
                field_name = field_parts[0]
                related_field = field_parts[1]
                # Appliquer un filtre 'like' sur un champ relationnel (e.g. user.first_name)
                related_model = model_class._meta.get_field(field_name).related_model
                search_conditions |= Q(**{f"{field_name}__{related_field}__icontains": value})
            else:
                # Appliquer une recherche 'like' sur un champ simple (e.g. user.first_name)
                search_conditions |= Q(**{f"{field}__icontains": value})

        return queryset.filter(search_conditions)


    def _generate_dynamic_data(self, queryset, model, fields):
        """
        Génère dynamiquement les données en suivant les relations et champs spécifiés.
        """
        results = []

        for obj in queryset:
            item = {}
            for key, path in fields.items():
                try:
                    if isinstance(path, list) and path == ['object']:
                        # Sérialiser l'objet complet si spécifié avec ['object']
                        related_model = model._meta.get_field(key).related_model
                        related_obj = getattr(obj, key, None)
                        if related_obj:
                            item[key] = self._serialize_related_object(related_obj, related_model)
                        else:
                            item[key] = None
                    else:
                        # Retourner l'ID ou un champ spécifique
                        value = self._get_field_value(obj, path.split('.'), model)
                        item[key] = value
                except AttributeError:
                    item[key] = None  # Champ invalide ou non défini
            results.append(item)

        return results

    def _get_field_value(self, obj, path, model):
        """
        Récupère la valeur d'un champ ou d'une relation en suivant un chemin.
        """
        current = obj
        for i, part in enumerate(path):
            try:
                field = model._meta.get_field(part)
                if field.is_relation:
                    current = getattr(current, part)
                    if current is None:
                        return None  # La relation est vide

                    if i == len(path) - 1:  # Dernier élément, retourner l'ID si c'est une relation simple
                        return current.id

                    model = field.related_model
                else:
                    current = getattr(current, part)
            except FieldDoesNotExist:
                raise AttributeError(f"Le champ '{part}' n'existe pas sur {model}.")
        return current
    
    def _serialize_related_object(self, related_obj, model):
        """
        Sérialise un objet lié en retournant tous ses champs sous forme de dictionnaire JSON.
        """
        related_data = {}
        for field in model._meta.fields:
            field_name = field.name
            value = getattr(related_obj, field_name, None)

            # Si le champ est une autre relation, retourner son ID
            if model._meta.get_field(field_name).is_relation:
                related_data[field_name] = value.id if value else None
            else:
                related_data[field_name] = value

        return related_data

    def _serialize_instance(self, instance):
        """
        Sérialise une instance du modèle en JSON natif avec prise en charge des relations.
        """
        data = {}
        for field in instance._meta.get_fields():
            field_name = field.name
            value = getattr(instance, field_name, None)

            if field.is_relation:  # Gestion des relations
                if value is None:
                    data[field_name] = None
                elif field.many_to_one or field.one_to_one:  # Relation unique
                    data[field_name] = value.pk  # Retourne uniquement l'ID
                elif field.many_to_many:  # Relations multiples
                    data[field_name] = [obj.pk for obj in value.all()]
            else:  # Champs simples
                data[field_name] = value

        return data