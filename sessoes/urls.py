from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FilmeViewSet,
    IngressoViewSet,
    SalaViewSet,
    SessaoViewSet,
    resumo_sessoes,
)

# Gera as rotas do CRUD de sessões.
router = DefaultRouter()
router.register('filmes', FilmeViewSet, basename='filme')
router.register('salas', SalaViewSet, basename='sala')
router.register('sessoes', SessaoViewSet, basename='sessao')
router.register('ingressos', IngressoViewSet, basename='ingresso')

urlpatterns = [
    path('sessoes/resumo/', resumo_sessoes, name='sessoes-resumo'),
    path('', include(router.urls)),
]
