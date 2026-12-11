from django.contrib import admin

from .models import Filme, Ingresso, Sala, Sessao


@admin.register(Filme)
class FilmeAdmin(admin.ModelAdmin):
    list_display = ('id', 'titulo', 'duracao_min', 'classificacao')
    list_filter = ('classificacao',)
    search_fields = ('titulo', 'sinopse')


@admin.register(Sala)
class SalaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nome', 'capacidade', 'tipo', 'ativa')
    list_filter = ('tipo', 'ativa')
    search_fields = ('nome',)


class IngressoInline(admin.TabularInline):
    model = Ingresso
    extra = 0


@admin.register(Sessao)
class SessaoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'filme',
        'sala',
        'horario',
        'preco_ingresso',
        'lugares_ocupados',
        'lugares_total',
        'legendado',
    )
    list_filter = ('sala', 'legendado', 'horario')
    search_fields = ('filme__titulo', 'sala__nome')
    inlines = [IngressoInline]


@admin.register(Ingresso)
class IngressoAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'codigo',
        'sessao',
        'assento',
        'tipo',
        'valor_pago',
        'data_compra',
    )
    list_filter = ('tipo', 'sessao', 'data_compra')
    search_fields = ('codigo', 'assento', 'sessao__filme__titulo')
