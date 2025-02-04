from rest_framework.routers import DefaultRouter
from .views import ApplicationViewSet

router = DefaultRouter()
router.register(r'applications', ApplicationViewSet)  # Route pour le ViewSet

urlpatterns = [
    # Autres URLs
]

urlpatterns += router.urls  # Ajoute les URLs du routeur
