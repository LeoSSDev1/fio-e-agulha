from django.contrib import admin
from .models import Categoria, Servico, Pedido

admin.site.register(Categoria)
admin.site.register(Pedido)


@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ["nome", "preco", "categoria", "ativo"]
    list_filter = ["categoria", "ativo"]
    search_fields = ["nome", "descricao"]
    ordering = ["nome"]
    list_per_page = 25
