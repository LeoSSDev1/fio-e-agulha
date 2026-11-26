from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

# Recuperação de senha: mecanismo nativo do Django (usa as telas do admin)
urlpatterns = [
    path('', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('perfil/', views.perfil, name='perfil'),
    path('alterar-senha/', auth_views.PasswordChangeView.as_view(
        template_name='alterar_senha.html', success_url='/login/perfil/'), name='alterar-senha'),
    path('cadastro/', views.cadastro, name='cadastro'),

    path('esqueci-senha/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('esqueci-senha/enviado/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('redefinir/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('redefinir/concluido/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
]
