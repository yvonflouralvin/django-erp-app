# core/views.py
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import Permission
from core.models import User, ListView, FormView
from rest_framework import status
import json
from django.http import JsonResponse
from django.views import View
from django.contrib.auth.hashers import make_password
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from celery.result import AsyncResult
from .serializers import UserSerializer, FormViewSerializer
from rest_framework.decorators import action
from rest_framework import viewsets, permissions
from django.utils.module_loading import import_string
from core.utils import Paginator

class AddPermissionToUserView(APIView):
    permission_classes = [IsAuthenticated]  # S'assurer que l'utilisateur est authentifié

    def post(self, request, *args, **kwargs):
        # Récupérer les paramètres user_id et permission_id depuis la requête
        user_id = request.data.get("user_id")
        permission_id = request.data.get("permission_id")

        # Vérifier que les deux paramètres sont fournis
        if not user_id or not permission_id:
            return Response(
                {"error": "user_id and permission_id are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Récupérer l'utilisateur par son ID
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            # Récupérer la permission par son ID
            permission = Permission.objects.get(codename=permission_id)
            
        except Permission.DoesNotExist:
            return Response(
                {"error": "Permission not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Ajouter la permission à l'utilisateur
        user.user_permissions.add(permission)
        user.save()

        # Retourner une réponse JSON confirmant l'ajout de la permission
        return Response(
            {"message": f"Permission '{permission.codename}' added to user '{user.username}'"},
            status=status.HTTP_200_OK
        )

class RemovePermissionFromUserView(APIView):
    permission_classes = [IsAuthenticated]  # S'assurer que l'utilisateur est authentifié

    def post(self, request, *args, **kwargs):
        # Récupérer les paramètres user_id et permission_id depuis la requête
        user_id = request.data.get("user_id")
        permission_id = request.data.get("permission_id")

        # Vérifier que les deux paramètres sont fournis
        if not user_id or not permission_id:
            return Response(
                {"error": "user_id and permission_id are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Récupérer l'utilisateur par son ID
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            # Récupérer la permission par son ID
            permission = Permission.objects.get(codename=permission_id)
        except Permission.DoesNotExist:
            return Response(
                {"error": "Permission not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Vérifier si l'utilisateur a déjà cette permission
        if permission not in user.user_permissions.all():
            return Response(
                {"error": f"User does not have the '{permission.codename}' permission."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Retirer la permission de l'utilisateur
        user.user_permissions.remove(permission)
        user.save()

        # Retourner une réponse JSON confirmant la suppression de la permission
        return Response(
            {"message": f"Permission '{permission.codename}' removed from user '{user.username}'"},
            status=status.HTTP_200_OK
        )


class UserDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        # Récupérer le paramètre 'permissions' dans la requête GET
        include_permissions = request.query_params.get('permissions', 'false').lower() == 'true'
        
        user: User = request.user
        user_data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "name": user.name,
            "is_superuser": user.is_superuser,
            "is_staff": user.is_staff,
            "phone": user.phone
            # Ajoute d'autres champs si nécessaire
        }

        if include_permissions:
            # Récupérer les permissions de l'utilisateur
            user_permissions = [perm.codename for perm in user.user_permissions.all()]
            user_data["permissions"] = user_permissions

            # Récupérer les groupes de l'utilisateur
            user_groups = [group.name for group in user.groups.all()]
            user_data["groups"] = user_groups

        return Response(user_data, status=status.HTTP_200_OK)

class OneUserDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, id):

        try:
            # Récupérer le paramètre 'permissions' dans la requête GET
            include_permissions = request.query_params.get('permissions', 'false').lower() == 'true'
            
            user = User.objects.get(id=id)
            user_data = {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "last_name": user.last_name,
                "first_name": user.first_name
                # Ajoute d'autres champs si nécessaire
            }

            if include_permissions:
                # Récupérer les permissions de l'utilisateur
                user_permissions = [perm.codename for perm in user.user_permissions.all()]
                user_data["permissions"] = user_permissions

                # Récupérer les groupes de l'utilisateur
                user_groups = [group.name for group in user.groups.all()]
                user_data["groups"] = user_groups

            return Response(user_data, status=status.HTTP_200_OK)
        except: 
            return Response({}, status=404)


    

@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(View):
    def post(self, request):
        try:
            # Charger les données JSON
            data = json.loads(request.body)

            # Extraire les informations de l'utilisateur
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')

            # Vérifier que toutes les données nécessaires sont présentes
            if not username or not email or not password:
                return JsonResponse({'error': 'Tous les champs sont requis.'}, status=400)

            # Créer l'utilisateur
            user = User(
                username=username,
                email=email,
                password=make_password(password)  # Chiffrement du mot de passe
            )
            user.save()

            return JsonResponse({'message': 'Utilisateur créé avec succès.', 'user_id': user.id}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Données JSON invalides.'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


def task_status(request, task_id):
    # Create an AsyncResult instance using the task ID
    task_result = AsyncResult(task_id)

    # Check the task status
    if task_result.ready():
        result = task_result.result  # This is the result of the task
        status = 'Completed'
    else:
        result = None
        status = task_result.status  # This could be 'PENDING', 'STARTED', 'SUCCESS', etc.

    return JsonResponse({'task_id': task_id, 'status': status, 'result': result})


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer 
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get', 'put'], url_path='me')
    def me(self, request):
        user = request.user
        
        if request.method == 'GET':
            serializer = self.get_serializer(user)
            return Response(serializer.data)

        elif request.method == 'PUT':
            serializer = self.get_serializer(user, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

class DynamicViewSetProxy(APIView):
    def get_viewset_instance(self, viewset_name, request, *args, **kwargs):
        """
        Charge dynamiquement un ViewSet et le configure avec la requête.
        """
        try:
            list_view = ListView.objects.get(id=viewset_name)
            # Importer le ViewSet dynamiquement
            viewset_class = import_string(f"{list_view.controller}")

            if not hasattr(viewset_class, 'as_view'):
                return None, Response(
                    {"error": f"{viewset_name} n'est pas un ViewSet valide"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Instancier le ViewSet
            viewset = viewset_class()
            viewset.request = request  # Associer la requête au ViewSet
            viewset.args = args
            viewset.kwargs = kwargs

            return viewset, None
        except ImportError:
            return None, Response(
                {"error": f"Le ViewSet {viewset_name} n'existe pas"},
                status=status.HTTP_404_NOT_FOUND
            )
    def dispatch_action(self, request, viewset, action_name, *args, **kwargs):
        """
        Vérifie si l'action existe dans le ViewSet et l'exécute.
        """
        if hasattr(viewset, action_name):
            action_method = getattr(viewset, action_name)
            return action_method(request, *args, **kwargs)

        return Response(
            {"error": f"L'action {action_name} n'existe pas dans {viewset.__class__.__name__}"},
            status=status.HTTP_400_BAD_REQUEST
        )

    def get(self, request, viewset_name, action_name=None, *args, **kwargs):
        viewset, error_response = self.get_viewset_instance(viewset_name, request, *args, **kwargs)
        if error_response:
            return error_response

        if action_name:
            return self.dispatch_action(request, viewset, action_name, *args, **kwargs)

        return viewset.list(request, *args, **kwargs)

    def post(self, request, viewset_name, action_name=None, *args, **kwargs):
        viewset, error_response = self.get_viewset_instance(viewset_name, request, *args, **kwargs)
        if error_response:
            return error_response

        if action_name:
            return self.dispatch_action(request, viewset, action_name, *args, **kwargs)

        return viewset.create(request, *args, **kwargs)

    def put(self, request, viewset_name, action_name=None, *args, **kwargs):
        viewset, error_response = self.get_viewset_instance(viewset_name, request, *args, **kwargs)
        if error_response:
            return error_response

        if action_name:
            return self.dispatch_action(request, viewset, action_name, *args, **kwargs)

        return viewset.update(request, *args, **kwargs)

    def delete(self, request, viewset_name, action_name=None, *args, **kwargs):
        viewset, error_response = self.get_viewset_instance(viewset_name, request, *args, **kwargs)
        if error_response:
            return error_response

        if action_name:
            return self.dispatch_action(request, viewset, action_name, *args, **kwargs)

        return viewset.destroy(request, *args, **kwargs)



class FormViewSet(viewsets.ModelViewSet):

    queryset = FormView.objects.all()
    serializer_class = FormViewSerializer
    pagination_class = Paginator
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]