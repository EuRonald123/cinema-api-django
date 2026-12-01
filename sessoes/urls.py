from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import SessaoViewSet

# gera as rotas /api/sessoes/ e /api/sessoes/<id>/
router = DefaultRouter()
router.register('sessoes', SessaoViewSet, basename='sessao')

urlpatterns = [
    path('', include(router.urls)),
]
