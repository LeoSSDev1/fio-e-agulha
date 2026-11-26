from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect

from .forms import CadastroForm
from .models import Perfil


@login_required
def dashboard(request):
    # admin/superusuário nunca fica sem perfil (evita erro 500)
    perfil, _ = Perfil.objects.get_or_create(
        usuario=request.user,
        defaults={'tipo_usuario': 'administrador' if request.user.is_superuser else 'cliente'})

    if perfil.tipo_usuario == 'administrador' or request.user.is_superuser:
        return redirect('/admin/')
    return render(request, 'dashboard.html')


@login_required
def perfil(request):
    if request.method == 'POST':
        u = request.user
        u.first_name = request.POST.get('nome', '')
        u.last_name = request.POST.get('sobrenome', '')
        u.email = request.POST.get('email', '')
        u.save()
        messages.success(request, 'Dados atualizados com sucesso.')
        return redirect('perfil')
    return render(request, 'perfil.html')


def cadastro(request):
    form = CadastroForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        usuario = form.save()
        Perfil.objects.create(usuario=usuario, tipo_usuario='cliente')
        messages.success(request, 'Conta criada! Faça seu login.')
        return redirect('login')
    return render(request, 'cadastro.html', {'form': form})
