from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('quem-somos/', views.quem_somos, name='quem_somos'),
    path('produtos/', views.produtos, name='produtos'),
    path('comprar/<int:id_servico>/', views.comprar, name='comprar'),
    path('meus-pedidos/', views.meus_pedidos, name='meus_pedidos'),

    path('servicos', views.servicos, name='servicos'),
    path('add-servico', views.addServico, name='addServico'),
    path('edit-servico/<int:id_servico>', views.editServico, name='editServico'),
    path('del-servico/<int:id_servico>', views.delServico, name='delServico'),

    path('integrantes', views.integrantes, name='integrantes'),
    path('add-integrante', views.addIntegrante, name='addIntegrante'),
    path('edit-integrante/<int:id_integrante>/', views.editIntegrante, name='editIntegrante'),
    path('del-integrante/<int:id_integrante>/', views.delIntegrantes, name='delIntegrante'),

    path('relatorios/', views.relatorios, name='relatorios'),
    path('categoria-api/', views.categoriasAPI, name='categoriasAPI'),
    path('categoria-api/<int:id_categoria>/', views.categoriaAPI, name='categoriaAPI'),
]
