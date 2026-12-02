from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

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

    @action(detail=True, methods=['post'])
    def vender_ingresso(self, request, pk=None):
        sessao = self.get_object()

        # Verifica se ainda existem lugares disponíveis.
        if sessao.lugares_ocupados >= sessao.lugares_total:
            return Response(
                {'erro': 'Sessão lotada. Não há lugares disponíveis.'},
                status=status.HTTP_409_CONFLICT
            )

        # Registra a venda de um ingresso.
        sessao.lugares_ocupados += 1
        sessao.save(update_fields=['lugares_ocupados'])

        return Response(
            {
                'mensagem': 'Ingresso vendido com sucesso.',
                'sessao': SessaoSerializer(sessao).data
            },
            status=status.HTTP_200_OK
        )
