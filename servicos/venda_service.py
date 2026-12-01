from typing import List, Optional

from dominio.excecoes import ValidacaoError
from dominio.pagamento import Cartao, Dinheiro, Pagamento, Pix
from dominio.produto import ProdutoUnitario
from dominio.usuario import Usuario
from dominio.venda import Venda
from repositorios.repositorio_cliente import RepositorioCliente
from repositorios.repositorio_produto import RepositorioProduto
from repositorios.repositorio_venda import RepositorioVenda
from servicos.conversao import para_decimal, para_inteiro


class VendaService:

    def __init__(
        self,
        repositorio_venda: RepositorioVenda,
        repositorio_produto: RepositorioProduto,
        repositorio_cliente: RepositorioCliente,
    ):
        self._repositorio_venda = repositorio_venda
        self._repositorio_produto = repositorio_produto
        self._repositorio_cliente = repositorio_cliente

    def nova_venda(self, operador: Usuario, cliente_id: Optional[str] = None) -> Venda:
        cliente = self._repositorio_cliente.buscar(cliente_id) if cliente_id else None
        venda = Venda(operador=operador, cliente=cliente)
        self._repositorio_venda.adicionar(venda)
        self._repositorio_venda.salvar()
        return venda

    def adicionar_item(self, venda_id: str, produto_id: str, quantidade) -> Venda:
        venda = self._repositorio_venda.buscar(venda_id)
        produto = self._repositorio_produto.buscar(produto_id)
        quantidade = (
            para_inteiro(quantidade, "quantidade")
            if isinstance(produto, ProdutoUnitario)
            else para_decimal(quantidade, "quantidade")
        )
        venda.adicionar_item(produto, quantidade)
        self._repositorio_venda.salvar()
        return venda

    def remover_item(self, venda_id: str, produto_id: str) -> Venda:
        venda = self._repositorio_venda.buscar(venda_id)
        produto = self._repositorio_produto.buscar(produto_id)
        venda.remover_item(produto)
        self._repositorio_venda.salvar()
        return venda

    def aplicar_desconto(self, venda_id: str, pct, usuario: Usuario) -> Venda:
        venda = self._repositorio_venda.buscar(venda_id)
        venda.aplicar_desconto(para_decimal(pct, "desconto"), usuario)
        self._repositorio_venda.salvar()
        return venda

    def pagar(
        self,
        venda_id: str,
        forma: str,
        valor_recebido=None,
        bandeira: Optional[str] = None,
    ) -> Venda:
        venda = self._repositorio_venda.buscar(venda_id)
        pagamento = self._montar_pagamento(forma, valor_recebido, bandeira)
        venda.pagar(pagamento)
        self._repositorio_venda.salvar()
        self._repositorio_produto.salvar()
        return venda

    def cancelar(self, venda_id: str, usuario: Usuario, motivo: str) -> Venda:
        venda = self._repositorio_venda.buscar(venda_id)
        venda.cancelar(usuario, motivo)
        self._repositorio_venda.salvar()
        self._repositorio_produto.salvar()
        return venda

    def listar_vendas(self) -> List[Venda]:
        return self._repositorio_venda.listar()

    def buscar_venda(self, venda_id: str) -> Venda:
        return self._repositorio_venda.buscar(venda_id)

    @staticmethod
    def _montar_pagamento(forma: str, valor_recebido, bandeira: Optional[str]) -> Pagamento:
        if forma == "dinheiro":
            return Dinheiro(para_decimal(valor_recebido, "valor_recebido"))
        if forma == "pix":
            return Pix()
        if forma == "cartao":
            return Cartao(bandeira)
        raise ValidacaoError(f"Forma de pagamento desconhecida: {forma}")
