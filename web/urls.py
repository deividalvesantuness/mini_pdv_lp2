from django.urls import path

from web import views

urlpatterns = [
    path("login/", views.login, name="login"),
    path("logout/", views.logout, name="logout"),
    path("", views.vendas, name="vendas"),
    path("vendas/nova/", views.nova_venda, name="nova_venda"),
    path("vendas/<str:venda_id>/", views.detalhe_venda, name="detalhe_venda"),
    path("vendas/<str:venda_id>/adicionar-item/", views.adicionar_item, name="adicionar_item"),
    path("vendas/<str:venda_id>/remover-item/", views.remover_item, name="remover_item"),
    path("vendas/<str:venda_id>/desconto/", views.aplicar_desconto, name="aplicar_desconto"),
    path("vendas/<str:venda_id>/pagar/", views.pagar, name="pagar"),
    path("vendas/<str:venda_id>/cancelar/", views.cancelar, name="cancelar"),
    path("produtos/", views.produtos, name="produtos"),
    path("produtos/novo/", views.cadastrar_produto, name="cadastrar_produto"),
    path("produtos/<str:produto_id>/editar/", views.editar_produto, name="editar_produto"),
    path("produtos/<str:produto_id>/ativar/", views.ativar_produto, name="ativar_produto"),
    path("produtos/<str:produto_id>/desativar/", views.desativar_produto, name="desativar_produto"),
    path("produtos/<str:produto_id>/repor/", views.repor_estoque, name="repor_estoque"),
    path("clientes/", views.clientes, name="clientes"),
    path("clientes/novo/", views.cadastrar_cliente, name="cadastrar_cliente"),
    path("usuarios/", views.usuarios, name="usuarios"),
    path("usuarios/novo/", views.cadastrar_usuario, name="cadastrar_usuario"),
    path("relatorios/", views.relatorios, name="relatorios"),
]
