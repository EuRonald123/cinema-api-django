from rest_framework import serializers

from .models import Sessao


class SessaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sessao
        fields = [
            'id',
            'filme',
            'sala',
            'horario',
            'preco_ingresso',
            'lugares_total',
            'lugares_ocupados',
            'legendado',
            'criado_em',
        ]
        read_only_fields = ['id', 'criado_em']
