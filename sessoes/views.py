from django.db.models import Count, F, Sum
from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Filme, Ingresso, Sala, Sessao
from .serializers import (
    FilmeSerializer,
    IngressoSerializer,
    SalaSerializer,
    SessaoSerializer,
)


class ProtectDeleteMixin:
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {
                    'erro': (
                        'Não é possível remover este registro porque ele está '
                        'em uso por outros registros.'
                    )
                },
                status=status.HTTP_409_CONFLICT,
            )


class FilmeViewSet(ProtectDeleteMixin, viewsets.ModelViewSet):
    queryset = Filme.objects.all()
    serializer_class = FilmeSerializer

    @action(detail=False, methods=['get'])
    def estatisticas(self, request):
        """Retorna estatísticas agregadas de sessões e ocupação por filme."""
        # Calcula a contagem de sessões e a soma de lugares ocupados no banco
        # via annotate (rota automática: GET /api/filmes/estatisticas/).
        filmes = Filme.objects.annotate(
            total_sessoes=Count('sessoes', distinct=True),
            total_lugares_ocupados=Sum('sessoes__lugares_ocupados'),
        )
        dados = [
            {
                'id': filme.id,
                'titulo': filme.titulo,
                'total_sessoes': filme.total_sessoes,
                # Sum retorna None quando o filme ainda não possui sessões;
                # "or 0" garante um retorno numérico limpo.
                'total_lugares_ocupados': filme.total_lugares_ocupados or 0,
            }
            for filme in filmes
        ]
        return Response(dados, status=status.HTTP_200_OK)


class SalaViewSet(ProtectDeleteMixin, viewsets.ModelViewSet):
    queryset = Sala.objects.all()
    serializer_class = SalaSerializer


class SessaoViewSet(ProtectDeleteMixin, viewsets.ModelViewSet):
    queryset = Sessao.objects.all()
    serializer_class = SessaoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        filme = self.request.query_params.get('filme')
        if filme:
            if filme.isdigit():
                queryset = queryset.filter(filme_id=int(filme))
            else:
                queryset = queryset.filter(filme__titulo__icontains=filme)

        sala = self.request.query_params.get('sala')
        if sala:
            if sala.isdigit():
                queryset = queryset.filter(sala_id=int(sala))
            else:
                queryset = queryset.filter(sala__nome__icontains=sala)

        return queryset

    @action(detail=True, methods=['post'])
    def vender_ingresso(self, request, pk=None):
        sessao = self.get_object()

        if sessao.lugares_ocupados >= sessao.lugares_total:
            return Response(
                {'erro': 'Sessão lotada. Não há lugares disponíveis.'},
                status=status.HTTP_409_CONFLICT,
            )

        sessao.lugares_ocupados += 1
        sessao.save(update_fields=['lugares_ocupados'])

        return Response(
            {
                'mensagem': 'Ingresso vendido com sucesso.',
                'sessao': SessaoSerializer(sessao).data,
            },
            status=status.HTTP_200_OK,
        )


class IngressoViewSet(viewsets.ModelViewSet):
    queryset = Ingresso.objects.all()
    serializer_class = IngressoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        sessao = self.request.query_params.get('sessao')

        if sessao:
            if sessao.isdigit():
                queryset = queryset.filter(sessao_id=int(sessao))
            else:
                return queryset.none()

        return queryset


@api_view(['GET'])
def resumo_sessoes(request):
    sessoes = Sessao.objects.all()

    totais = sessoes.aggregate(
        total_lugares=Sum('lugares_total'),
        total_lugares_ocupados=Sum('lugares_ocupados'),
    )
    total_lugares = totais['total_lugares'] or 0
    total_lugares_ocupados = totais['total_lugares_ocupados'] or 0

    return Response({
        'total_sessoes': sessoes.count(),
        'sessoes_legendadas': sessoes.filter(legendado=True).count(),
        'sessoes_lotadas': sessoes.filter(
            lugares_ocupados__gte=F('lugares_total')
        ).count(),
        'total_lugares': total_lugares,
        'total_lugares_ocupados': total_lugares_ocupados,
        'lugares_disponiveis': total_lugares - total_lugares_ocupados,
    })
