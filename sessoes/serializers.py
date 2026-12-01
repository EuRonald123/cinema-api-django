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

    def validate_preco_ingresso(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'O preço do ingresso deve ser maior que zero.'
            )
        return value

    def validate(self, attrs):
        lugares_total = attrs.get(
            'lugares_total',
            self.instance.lugares_total if self.instance else None,
        )
        lugares_ocupados = attrs.get(
            'lugares_ocupados',
            self.instance.lugares_ocupados if self.instance else 0,
        )

        if lugares_total is not None and lugares_total <= 0:
            raise serializers.ValidationError({
                'lugares_total': 'O total de lugares deve ser maior que zero.'
            })

        if lugares_total is not None and lugares_ocupados > lugares_total:
            raise serializers.ValidationError({
                'lugares_ocupados': 'Os lugares ocupados não podem ultrapassar o total de lugares da sala.'
            })

        return attrs
