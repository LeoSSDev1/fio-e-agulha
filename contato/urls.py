from django.urls import path
from . import views

urlpatterns = [
    path('', views.novo_contato, name='novo_contato'),
    path('lista/', views.lista_contatos, name='lista_contatos'),
    path('excluir/<int:id_contato>/', views.del_contato, name='del_contato'),
]
