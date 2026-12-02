from rest_framework import viewsets

from .models import Sessao
from .serializers import SessaoSerializer


# Cria os endpoints básicos do CRUD.
class SessaoViewSet(viewsets.ModelViewSet):
    queryset = Sessao.objects.all()
    serializer_class = SessaoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        # Filtro pelo nome do filme.
        filme = self.request.query_params.get('filme')
        if filme:
            queryset = queryset.filter(filme__icontains=filme)

        # Filtro pelo nome da sala.
        sala = self.request.query_params.get('sala')
        if sala:
            queryset = queryset.filter(sala__icontains=sala)

        return queryset
