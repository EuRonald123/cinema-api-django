from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import SessaoViewSet, resumo_sessoes

# Gera as rotas do CRUD de sessões.
router = DefaultRouter()
router.register('sessoes', SessaoViewSet, basename='sessao')

urlpatterns = [
    path('sessoes/resumo/', resumo_sessoes, name='sessoes-resumo'),
    path('', include(router.urls)),
]
