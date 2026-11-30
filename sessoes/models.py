from django.db import models


class Sessao(models.Model):
    filme = models.CharField(max_length=150)
    sala = models.CharField(max_length=50)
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
        return f"{self.filme} - {self.sala} ({self.horario})"
