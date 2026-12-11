from django.db import models


class Filme(models.Model):
    titulo = models.CharField(max_length=150)
    duracao_min = models.PositiveIntegerField()
    classificacao = models.CharField(
        max_length=10,
        choices=[
            ('livre', 'Livre'),
            ('12', '12 anos'),
            ('14', '14 anos'),
            ('16', '16 anos'),
            ('18', '18 anos'),
        ],
    )
    sinopse = models.TextField()

    class Meta:
        ordering = ['titulo']
        verbose_name = 'Filme'
        verbose_name_plural = 'Filmes'

    def __str__(self):
        return f"{self.titulo} ({self.classificacao})"


class Sala(models.Model):
    nome = models.CharField(max_length=30, unique=True)
    capacidade = models.PositiveIntegerField()
    tipo = models.CharField(
        max_length=10,
        choices=[('2d', '2D'), ('3d', '3D'), ('imax', 'IMAX')],
    )
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'Sala'
        verbose_name_plural = 'Salas'

    def __str__(self):
        return f"{self.nome} ({self.get_tipo_display()} - {self.capacidade} lugares)"


class Sessao(models.Model):
    filme = models.ForeignKey(Filme, on_delete=models.PROTECT, related_name='sessoes')
    sala = models.ForeignKey(Sala, on_delete=models.PROTECT, related_name='sessoes')
    horario = models.DateTimeField()
    preco_ingresso = models.DecimalField(max_digits=6, decimal_places=2)
    lugares_total = models.PositiveIntegerField()
    lugares_ocupados = models.PositiveIntegerField(default=0)
    legendado = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['horario']
        verbose_name = 'Sessão'
        verbose_name_plural = 'Sessões'

    def __str__(self):
        return f"{self.filme.titulo} - {self.sala.nome} ({self.horario})"


class Ingresso(models.Model):
    sessao = models.ForeignKey(Sessao, on_delete=models.PROTECT, related_name='ingressos')
    codigo = models.CharField(max_length=20, unique=True)
    assento = models.CharField(max_length=5)
    tipo = models.CharField(
        max_length=10,
        choices=[('inteira', 'Inteira'), ('meia', 'Meia')],
    )
    valor_pago = models.DecimalField(max_digits=6, decimal_places=2)
    data_compra = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data_compra']
        verbose_name = 'Ingresso'
        verbose_name_plural = 'Ingressos'
        constraints = [
            models.UniqueConstraint(
                fields=['sessao', 'assento'],
                name='unique_assento_por_sessao',
            ),
        ]

    def __str__(self):
        return f"{self.codigo} - {self.assento} ({self.sessao})"
