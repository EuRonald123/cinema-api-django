from django.db.models import Sum, F
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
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


@api_view(['GET'])
def resumo_sessoes(request):
    sessoes = Sessao.objects.all()

    total_sessoes = sessoes.count()

    sessoes_legendadas = sessoes.filter(legendado=True).count()

    sessoes_lotadas = sessoes.filter(
        lugares_ocupados__gte=F('lugares_total')
    ).count()

    totais = sessoes.aggregate(
        total_lugares=Sum('lugares_total'),
        total_lugares_ocupados=Sum('lugares_ocupados')
    )

    total_lugares = totais['total_lugares'] or 0
    total_lugares_ocupados = totais['total_lugares_ocupados'] or 0

    return Response({
        'total_sessoes': total_sessoes,
        'sessoes_legendadas': sessoes_legendadas,
        'sessoes_lotadas': sessoes_lotadas,
        'total_lugares': total_lugares,
        'total_lugares_ocupados': total_lugares_ocupados,
        'lugares_disponiveis': total_lugares - total_lugares_ocupados
    })
