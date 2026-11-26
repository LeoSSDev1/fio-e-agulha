import json
from urllib.parse import urlencode
from urllib.request import urlopen

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .forms import FormServico
from .models import Servico, Categoria, Pedido
from .serializers import CategoriaSerializer
from .supabase_client import get_supabase


# ---------- páginas públicas ----------
def index(request):
    return render(request, 'index.html')


def _equipe():
    """Integrantes do Supabase. Se o banco remoto falhar, devolve lista vazia + erro."""
    try:
        r = get_supabase().table('integrantes').select('*').order('id').execute()
        return r.data, None
    except Exception as e:
        return [], str(e)


def quem_somos(request):
    equipe, erro = _equipe()
    return render(request, 'quem_somos.html', {'equipe': equipe, 'erro': erro})


def produtos(request):
    locais = Servico.objects.filter(ativo=True).select_related('categoria')
    try:  # produtos de lojas parceiras (API externa)
        with urlopen('https://fakestoreapi.com/products', timeout=6) as resp:
            parceiros = json.loads(resp.read().decode('utf-8'))
    except Exception:
        parceiros = []
    return render(request, 'produtos.html', {'locais': locais, 'parceiros': parceiros})


@login_required
@require_POST
def comprar(request, id_servico):
    s = get_object_or_404(Servico, id=id_servico, ativo=True)
    Pedido.objects.create(usuario=request.user, servico=s, nome_servico=s.nome, preco=s.preco)
    messages.success(request, f'"{s.nome}" foi adicionado aos seus pedidos.')
    return redirect('produtos')


@login_required
def meus_pedidos(request):
    pedidos = Pedido.objects.filter(usuario=request.user).select_related('servico')
    total = sum(p.preco for p in pedidos)
    return render(request, 'meus_pedidos.html', {'pedidos': pedidos, 'total': total})


# ---------- serviços ----------
def _url(request, **novos):
    """Monta ?filtros mantendo os que já estão ativos (busca, categoria, preco, ordem)."""
    p = {k: v for k, v in request.GET.items() if v}
    for k, v in novos.items():
        if v is None:
            p.pop(k, None)
        else:
            p[k] = v
    return '?' + urlencode(p) if p else '?'


@login_required
def servicos(request):
    todos = Servico.objects.select_related('categoria')
    lista = todos

    busca = request.GET.get('busca', '')
    categoria = request.GET.get('categoria', '')
    preco = request.GET.get('preco', '')
    ordem = request.GET.get('ordem', 'nome')

    if busca:
        lista = lista.filter(nome__icontains=busca)
    if categoria:
        lista = lista.filter(categoria_id=categoria)
    if preco == 'baixo':
        lista = lista.filter(preco__lte=100)
    elif preco == 'medio':
        lista = lista.filter(preco__gt=100, preco__lte=300)
    elif preco == 'alto':
        lista = lista.filter(preco__gt=300)
    lista = lista.order_by({'menor': 'preco', 'maior': '-preco'}.get(ordem, 'nome'))

    ctx = {
        'servicos': lista,
        'busca': busca,
        'total': todos.count(),
        'ativos': todos.filter(ativo=True).count(),
        'mais_barato': todos.order_by('preco').first(),
        'mais_caro': todos.order_by('-preco').first(),
        'cats': [(c, _url(request, categoria=str(c.id)), categoria == str(c.id))
                 for c in Categoria.objects.filter(ativo=True)],
        'faixas': [(rot, _url(request, preco=v), preco == v) for v, rot in
                   [('baixo', 'Até R$ 100'), ('medio', 'R$ 100 - R$ 300'), ('alto', 'Acima de R$ 300')]],
        'ordens': [(rot, _url(request, ordem=v), ordem == v) for v, rot in
                   [('menor', 'Menor preço'), ('maior', 'Maior preço'), ('nome', 'Nome')]],
    }
    return render(request, 'servicos.html', ctx)


@login_required
def addServico(request):
    form = FormServico(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Serviço cadastrado.')
        return redirect('servicos')
    return render(request, 'servico_form.html', {'form': form, 'titulo': 'Cadastrar Serviço'})


@login_required
def editServico(request, id_servico):
    servico = get_object_or_404(Servico, id=id_servico)
    form = FormServico(request.POST or None, request.FILES or None, instance=servico)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Serviço atualizado.')
        return redirect('servicos')
    return render(request, 'servico_form.html', {'form': form, 'titulo': 'Editar Serviço', 'editando': True})


@login_required
@require_POST
def delServico(request, id_servico):
    get_object_or_404(Servico, id=id_servico).delete()
    messages.success(request, 'Serviço excluído.')
    return redirect('servicos')


# ---------- equipe (Supabase) ----------
def _dados_integrante(request):
    return {'nome': request.POST.get('nome'), 'cargo': request.POST.get('cargo'),
            'biografia': request.POST.get('biografia'), 'foto_url': request.POST.get('foto') or None}


@login_required
def integrantes(request):
    equipe, erro = _equipe()
    return render(request, 'integrantes.html', {'equipe': equipe, 'erro': erro})


@login_required
def addIntegrante(request):
    if request.method == 'POST':
        get_supabase().table('integrantes').insert(_dados_integrante(request)).execute()
        messages.success(request, 'Integrante cadastrado.')
        return redirect('integrantes')
    return render(request, 'integrante_form.html', {'titulo': 'Novo Integrante'})


@login_required
def editIntegrante(request, id_integrante):
    tabela = get_supabase().table('integrantes')
    if request.method == 'POST':
        tabela.update(_dados_integrante(request)).eq('id', id_integrante).execute()
        messages.success(request, 'Integrante atualizado.')
        return redirect('integrantes')
    dados = tabela.select('*').eq('id', id_integrante).execute().data
    if not dados:
        return redirect('integrantes')
    return render(request, 'integrante_form.html', {'titulo': 'Editar Integrante', 'i': dados[0]})


@login_required
@require_POST
def delIntegrantes(request, id_integrante):
    get_supabase().table('integrantes').delete().eq('id', id_integrante).execute()
    messages.success(request, 'Integrante excluído.')
    return redirect('integrantes')


# ---------- relatórios ----------
@login_required
def relatorios(request):
    todos = Servico.objects.all()
    ativos = todos.filter(ativo=True).count()
    inativos = todos.filter(ativo=False).count()
    cats = todos.values('categoria__nome').annotate(qtd=Count('id')).order_by('categoria__nome')
    return render(request, 'relatorio.html', {
        'total': ativos + inativos, 'ativos': ativos, 'inativos': inativos,
        'categorias_labels': [c['categoria__nome'] or 'Sem categoria' for c in cats],
        'categorias_valores': [c['qtd'] for c in cats],
        'status_labels': ['Ativos', 'Inativos'],
        'status_valores': [ativos, inativos],
    })


# ---------- API REST de categorias (aula) ----------
@api_view(['GET', 'POST'])
def categoriasAPI(request):
    if request.method == 'GET':
        return Response(CategoriaSerializer(Categoria.objects.all(), many=True).data)
    serializer = CategoriaSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'DELETE', 'PUT'])
def categoriaAPI(request, id_categoria):
    try:
        categoria = Categoria.objects.get(id=id_categoria)
    except Categoria.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    if request.method == 'GET':
        return Response(CategoriaSerializer(categoria).data)
    if request.method == 'DELETE':
        categoria.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    serializer = CategoriaSerializer(categoria, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
