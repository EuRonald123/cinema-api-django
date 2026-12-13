from rest_framework import serializers

from .models import Filme, Ingresso, Sala, Sessao


class FilmeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Filme
        fields = ['id', 'titulo', 'duracao_min', 'classificacao', 'sinopse']
        read_only_fields = ['id']

    def validate_duracao_min(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'A duração do filme deve ser maior que zero.'
            )
        return value


class SalaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sala
        fields = ['id', 'nome', 'capacidade', 'tipo', 'ativa']
        read_only_fields = ['id']

    def validate_capacidade(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'A capacidade da sala deve ser maior que zero.'
            )
        return value


class SessaoSerializer(serializers.ModelSerializer):
    filme = serializers.PrimaryKeyRelatedField(
        queryset=Filme.objects.all(),
        error_messages={'does_not_exist': 'Filme não encontrado.'},
    )
    sala = serializers.PrimaryKeyRelatedField(
        queryset=Sala.objects.all(),
        error_messages={'does_not_exist': 'Sala não encontrada.'},
    )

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
        sala = attrs.get('sala', self.instance.sala if self.instance else None)
        lugares_total = attrs.get(
            'lugares_total',
            self.instance.lugares_total if self.instance else None,
        )
        lugares_ocupados = attrs.get(
            'lugares_ocupados',
            self.instance.lugares_ocupados if self.instance else 0,
        )

        # Impede o agendamento ou manutenção de sessão em uma sala inativa.
        if sala is not None and not sala.ativa:
            raise serializers.ValidationError({
                'sala': 'Não é possível agendar sessão em uma sala inativa.'
            })

        if lugares_total is not None and lugares_total <= 0:
            raise serializers.ValidationError({
                'lugares_total': 'O total de lugares deve ser maior que zero.'
            })

        if lugares_total is not None and lugares_ocupados > lugares_total:
            raise serializers.ValidationError({
                'lugares_ocupados': (
                    'Os lugares ocupados não podem ultrapassar o total de '
                    'lugares da sessão.'
                )
            })

        if sala is not None and lugares_total is not None:
            if lugares_total > sala.capacidade:
                raise serializers.ValidationError({
                    'lugares_total': (
                        'O total de lugares da sessão não pode ultrapassar '
                        'a capacidade da sala.'
                    )
                })

        return attrs


class IngressoSerializer(serializers.ModelSerializer):
    sessao = serializers.PrimaryKeyRelatedField(
        queryset=Sessao.objects.all(),
        error_messages={'does_not_exist': 'Sessão não encontrada.'},
    )

    class Meta:
        model = Ingresso
        fields = [
            'id',
            'sessao',
            'codigo',
            'assento',
            'tipo',
            'valor_pago',
            'data_compra',
        ]
        read_only_fields = ['id', 'data_compra']

    def validate_assento(self, value):
        # Normaliza o assento removendo espaços extras e padronizando em maiúsculas
        # antes da validação de unicidade por sessão (ex.: " a1 " -> "A1").
        assento = value.strip().upper()
        if not assento:
            raise serializers.ValidationError('O assento não pode estar vazio.')
        return assento

    def validate_valor_pago(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'O valor pago deve ser maior que zero.'
            )
        return value

    def validate(self, attrs):
        sessao = attrs.get(
            'sessao',
            self.instance.sessao if self.instance else None,
        )
        assento = attrs.get(
            'assento',
            self.instance.assento if self.instance else None,
        )

        if sessao is not None and assento is not None:
            ingressos = Ingresso.objects.filter(
                sessao=sessao,
                assento=assento,
            )
            if self.instance:
                ingressos = ingressos.exclude(pk=self.instance.pk)
            if ingressos.exists():
                raise serializers.ValidationError({
                    'assento': 'Este assento já está ocupado nesta sessão.'
                })

        return attrs
