from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from app.models import Categoria, Servico
from login.models import Perfil


class Command(BaseCommand):
    help = 'Cria dados de exemplo do ateliê Fio & Agulha (pode rodar mais de uma vez).'

    def handle(self, *args, **opts):
        cats = {n: Categoria.objects.get_or_create(nome=n, defaults={'descricao': d})[0] for n, d in
                [('Costura', 'Ajustes e confecção'), ('Personalização', 'Bordados e customizações'),
                 ('Consultoria', 'Estilo e guarda-roupa')]}
        dados = [
            ('Ajuste de Barra', 'Barra de calças, saias e vestidos', 45, 'Costura', 'tesoura', True),
            ('Costura Sob Medida', 'Peça exclusiva feita para o seu corpo', 280, 'Costura', 'fita', True),
            ('Customização de Jaqueta', 'Patches, pintura e aplicações', 150, 'Personalização', 'agulha', True),
            ('Bordado Personalizado', 'Nome ou desenho bordado à mão', 90, 'Personalização', 'agulha', True),
            ('Consultoria de Estilo', 'Análise de cores e looks para você', 320, 'Consultoria', 'cabide', True),
            ('Organização de Armário', 'Triagem e montagem de looks', 200, 'Consultoria', 'cabide', False),
        ]
        for nome, desc, preco, cat, img, ativo in dados:
            Servico.objects.get_or_create(nome=nome, defaults={
                'descricao': desc, 'preco': preco, 'categoria': cats[cat],
                'imagem': f'servicos/{img}.svg', 'ativo': ativo})

        admin, novo = User.objects.get_or_create(username='admin', defaults={
            'is_staff': True, 'is_superuser': True, 'email': 'admin@fioeagulha.com'})
        if novo:
            admin.set_password('admin12345'); admin.save()
        Perfil.objects.get_or_create(usuario=admin, defaults={'tipo_usuario': 'administrador'})

        ana, novo = User.objects.get_or_create(username='ana', defaults={
            'first_name': 'Ana', 'email': 'ana@email.com'})
        if novo:
            ana.set_password('ana12345'); ana.save()
        Perfil.objects.get_or_create(usuario=ana, defaults={'tipo_usuario': 'cliente'})
        self.stdout.write(self.style.SUCCESS('Pronto! admin/admin12345  e  ana/ana12345'))
