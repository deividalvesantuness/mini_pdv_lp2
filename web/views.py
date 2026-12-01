from datetime import date
from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect, render

from aplicacao import (
    cliente_service,
    produto_service,
    relatorio_service,
    usuario_service,
    venda_service,
)
from dominio.excecoes import DominioError
from dominio.pagamento import Cartao, Dinheiro


def _usuario_logado(request):
    usuario_id = request.session.get("usuario_id")
    if not usuario_id:
        return None
    try:
        return usuario_service.buscar_usuario(usuario_id)
    except DominioError:
        return None


def login_obrigatorio(view):
    @wraps(view)
    def interna(request, *args, **kwargs):
        usuario = _usuario_logado(request)
        if usuario is None:
            return redirect("login")
        request.usuario = usuario
        return view(request, *args, **kwargs)

    return interna


def admin_obrigatorio(view):
    @login_obrigatorio
    @wraps(view)
    def interna(request, *args, **kwargs):
        if not request.usuario.pode_administrar():
            messages.error(request, "Acesso restrito a quem pode administrar.")
            return redirect("vendas")
        return view(request, *args, **kwargs)

    return interna


def _render(request, template, contexto=None):
    contexto = dict(contexto or {})
    contexto["usuario"] = getattr(request, "usuario", None)
    return render(request, template, contexto)


def _executar(request, acao, sucesso=None):
    """Roda a ação; mostra a mensagem da exceção de domínio ou o aviso de sucesso."""
    try:
        resultado = acao()
    except DominioError as erro:
        messages.error(request, str(erro))
        return None
    if sucesso:
        messages.success(request, sucesso)
    return resultado


# ---------- login ----------

def login(request):
    if request.method == "POST":
        try:
            usuario = usuario_service.login(request.POST.get("login", ""), request.POST.get("senha", ""))
        except DominioError as erro:
            messages.error(request, str(erro))
        else:
            request.session["usuario_id"] = usuario.id
            return redirect("vendas")
    return render(request, "web/login.html")


def logout(request):
    request.session.flush()
    return redirect("login")


# ---------- vendas ----------

@login_obrigatorio
def vendas(request):
    return _render(request, "web/vendas.html", {
        "vendas": venda_service.listar_vendas(),
        "clientes": cliente_service.listar_clientes(),
    })


@login_obrigatorio
def nova_venda(request):
    if request.method != "POST":
        return redirect("vendas")
    venda = _executar(request, lambda: venda_service.nova_venda(request.usuario, request.POST.get("cliente_id") or None))
    if venda is None:
        return redirect("vendas")
    return redirect("detalhe_venda", venda_id=venda.id)


@login_obrigatorio
def detalhe_venda(request, venda_id):
    venda = _executar(request, lambda: venda_service.buscar_venda(venda_id))
    if venda is None:
        return redirect("vendas")

    troco = None
    if isinstance(venda.pagamento, Dinheiro):
        troco = venda.pagamento.troco(venda.valor_final)

    return _render(request, "web/venda_detalhe.html", {
        "venda": venda,
        "produtos": [p for p in produto_service.listar_produtos() if p.ativo],
        "troco": troco,
        "bandeiras": Cartao.BANDEIRAS_ACEITAS,
    })


@login_obrigatorio
def adicionar_item(request, venda_id):
    if request.method == "POST":
        _executar(request, lambda: venda_service.adicionar_item(
            venda_id, request.POST.get("produto_id", ""), request.POST.get("quantidade")))
    return redirect("detalhe_venda", venda_id=venda_id)


@login_obrigatorio
def remover_item(request, venda_id):
    if request.method == "POST":
        _executar(request, lambda: venda_service.remover_item(venda_id, request.POST.get("produto_id", "")))
    return redirect("detalhe_venda", venda_id=venda_id)


@login_obrigatorio
def aplicar_desconto(request, venda_id):
    if request.method == "POST":
        _executar(request, lambda: venda_service.aplicar_desconto(
            venda_id, request.POST.get("desconto"), request.usuario), "Desconto aplicado.")
    return redirect("detalhe_venda", venda_id=venda_id)


@login_obrigatorio
def pagar(request, venda_id):
    if request.method == "POST":
        _executar(request, lambda: venda_service.pagar(
            venda_id,
            request.POST.get("forma", ""),
            request.POST.get("valor_recebido"),
            request.POST.get("bandeira"),
        ), "Venda paga.")
    return redirect("detalhe_venda", venda_id=venda_id)


@login_obrigatorio
def cancelar(request, venda_id):
    if request.method == "POST":
        _executar(request, lambda: venda_service.cancelar(
            venda_id, request.usuario, request.POST.get("motivo", "")), "Venda cancelada.")
    return redirect("detalhe_venda", venda_id=venda_id)


# ---------- produtos ----------

@login_obrigatorio
def produtos(request):
    return _render(request, "web/produtos.html", {"produtos": produto_service.listar_produtos()})


@admin_obrigatorio
def cadastrar_produto(request):
    if request.method == "POST":
        _executar(request, lambda: produto_service.cadastrar_produto(
            request.usuario,
            request.POST.get("tipo", ""),
            request.POST.get("nome", ""),
            request.POST.get("preco"),
            request.POST.get("estoque"),
        ), "Produto cadastrado.")
    return redirect("produtos")


@admin_obrigatorio
def editar_produto(request, produto_id):
    if request.method == "POST":
        _executar(request, lambda: produto_service.editar_produto(
            request.usuario, produto_id, request.POST.get("nome", ""), request.POST.get("preco")), "Produto atualizado.")
    return redirect("produtos")


@admin_obrigatorio
def ativar_produto(request, produto_id):
    if request.method == "POST":
        _executar(request, lambda: produto_service.ativar_produto(request.usuario, produto_id), "Produto ativado.")
    return redirect("produtos")


@admin_obrigatorio
def desativar_produto(request, produto_id):
    if request.method == "POST":
        _executar(request, lambda: produto_service.desativar_produto(request.usuario, produto_id), "Produto desativado.")
    return redirect("produtos")


@admin_obrigatorio
def repor_estoque(request, produto_id):
    if request.method == "POST":
        _executar(request, lambda: produto_service.repor_estoque(
            request.usuario, produto_id, request.POST.get("quantidade")), "Estoque reposto.")
    return redirect("produtos")


# ---------- clientes ----------

@login_obrigatorio
def clientes(request):
    return _render(request, "web/clientes.html", {"clientes": cliente_service.listar_clientes()})


@login_obrigatorio
def cadastrar_cliente(request):
    if request.method == "POST":
        _executar(request, lambda: cliente_service.cadastrar_cliente(
            request.POST.get("nome", ""), request.POST.get("cpf", "")), "Cliente cadastrado.")
    return redirect("clientes")


# ---------- usuários ----------

@admin_obrigatorio
def usuarios(request):
    return _render(request, "web/usuarios.html", {"usuarios": usuario_service.listar_usuarios(request.usuario)})


@admin_obrigatorio
def cadastrar_usuario(request):
    if request.method == "POST":
        _executar(request, lambda: usuario_service.cadastrar_usuario(
            request.usuario,
            request.POST.get("tipo", ""),
            request.POST.get("nome", ""),
            request.POST.get("login", ""),
            request.POST.get("senha", ""),
        ), "Usuário cadastrado.")
    return redirect("usuarios")


# ---------- relatórios ----------

@admin_obrigatorio
def relatorios(request):
    hoje = date.today()
    return _render(request, "web/relatorios.html", {
        "data": hoje,
        "do_dia": relatorio_service.relatorio_do_dia(request.usuario, hoje),
        "por_forma": relatorio_service.relatorio_por_forma_pagamento(request.usuario, hoje),
    })
