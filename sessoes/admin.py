from django.contrib import admin
from .models import Sessao


@admin.register(Sessao)
class SessaoAdmin(admin.ModelAdmin):
    list_display = ('id', 'filme', 'sala', 'horario', 'preco_ingresso', 'lugares_ocupados', 'lugares_total', 'legendado')
    list_filter = ('sala', 'legendado', 'horario')
    search_fields = ('filme', 'sala')
