from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from dominio.cliente import Cliente
from dominio.enums import StatusVenda
from dominio.excecoes import (
    DescontoExcedidoError,
    EstoqueInsuficienteError,
    PermissaoNegadaError,
    ProdutoInativoError,
    RegistroNaoEncontradoError,
    TransicaoInvalidaError,
    ValidacaoError,
    VendaVaziaError,
)
from dominio.pagamento import Pagamento
from dominio.produto import Produto, Quantidade
from dominio.usuario import Usuario
from dominio.valores import dinheiro, gerar_id


class ItemVenda:

    def __init__(self, produto: Produto, quantidade: Quantidade, preco_unitario: Optional[Decimal] = None):
        self._produto = produto
        self._quantidade = quantidade
        self._preco_unitario = dinheiro(preco_unitario) if preco_unitario is not None else produto.preco

    @property
    def produto(self) -> Produto:
        return self._produto

    @property
    def quantidade(self) -> Quantidade:
        return self._quantidade

    @property
    def preco_unitario(self) -> Decimal:
        return self._preco_unitario

    def subtotal(self) -> Decimal:
        return dinheiro(self._preco_unitario * Decimal(str(self._quantidade)))

    def somar_quantidade(self, quantidade: Quantidade) -> None:
        self._quantidade += quantidade


class Venda:

    TRANSICOES = {
        StatusVenda.ABERTA: {StatusVenda.PAGA, StatusVenda.CANCELADA},
        StatusVenda.PAGA: {StatusVenda.CANCELADA},
        StatusVenda.CANCELADA: set(),
    }

    def __init__(
        self,
        operador: Usuario,
        cliente: Optional[Cliente] = None,
        id: Optional[str] = None,
        itens: Optional[List[ItemVenda]] = None,
        desconto_pct: Decimal = Decimal("0"),
        status: StatusVenda = StatusVenda.ABERTA,
        pagamento: Optional[Pagamento] = None,
        valor_final: Optional[Decimal] = None,
        criada_em: Optional[datetime] = None,
        motivo_cancelamento: Optional[str] = None,
    ):
        self._id = id or gerar_id()
        self._operador = operador
        self._cliente = cliente
        self._itens: List[ItemVenda] = itens if itens is not None else []
        self._desconto_pct = desconto_pct
        self._status = status
        self._pagamento = pagamento
        self._valor_final = valor_final
        self._criada_em = criada_em or datetime.now()
        self._motivo_cancelamento = motivo_cancelamento

    @property
    def id(self) -> str:
        return self._id

    @property
    def operador(self) -> Usuario:
        return self._operador

    @property
    def cliente(self) -> Optional[Cliente]:
        return self._cliente

    @property
    def itens(self) -> List[ItemVenda]:
        return list(self._itens)

    @property
    def desconto_pct(self) -> Decimal:
        return self._desconto_pct

    @property
    def status(self) -> StatusVenda:
        return self._status

    @property
    def pagamento(self) -> Optional[Pagamento]:
        return self._pagamento

    @property
    def valor_final(self) -> Optional[Decimal]:
        return self._valor_final

    @property
    def criada_em(self) -> datetime:
        return self._criada_em

    @property
    def motivo_cancelamento(self) -> Optional[str]:
        return self._motivo_cancelamento

    def _mudar_status(self, novo_status: StatusVenda) -> None:
        permitidos = self.TRANSICOES.get(self._status, set())
        if novo_status not in permitidos:
            raise TransicaoInvalidaError(f"Não é possível mudar de {self._status.value} para {novo_status.value}.")
        self._status = novo_status

    def _exigir_aberta(self) -> None:
        if self._status != StatusVenda.ABERTA:
            raise TransicaoInvalidaError("Operação permitida apenas para venda ABERTA.")

    def _buscar_item(self, produto: Produto) -> Optional[ItemVenda]:
        for item in self._itens:
            if item.produto.id == produto.id:
                return item
        return None

    def adicionar_item(self, produto: Produto, quantidade: Quantidade) -> None:
        self._exigir_aberta()
        if not produto.ativo:
            raise ProdutoInativoError(f"Produto '{produto.nome}' está inativo.")
        produto.validar_quantidade(quantidade)

        item_existente = self._buscar_item(produto)
        quantidade_total = item_existente.quantidade + quantidade if item_existente else quantidade
        if not produto.estoque_disponivel(quantidade_total):
            raise EstoqueInsuficienteError(f"Estoque insuficiente para '{produto.nome}'.")

        if item_existente:
            item_existente.somar_quantidade(quantidade)
        else:
            self._itens.append(ItemVenda(produto, quantidade))

    def remover_item(self, produto: Produto) -> None:
        self._exigir_aberta()
        item = self._buscar_item(produto)
        if item is None:
            raise RegistroNaoEncontradoError(f"Produto '{produto.nome}' não está na venda.")
        self._itens.remove(item)

    def aplicar_desconto(self, pct: Decimal, usuario: Usuario) -> None:
        self._exigir_aberta()
        if pct < 0:
            raise ValidacaoError("Desconto não pode ser negativo.")
        if pct > usuario.limite_desconto_pct():
            raise DescontoExcedidoError(
                f"Desconto de {pct}% excede o limite de {usuario.limite_desconto_pct()}% do usuário."
            )
        self._desconto_pct = pct

    def subtotal(self) -> Decimal:
        total = sum((item.subtotal() for item in self._itens), Decimal("0"))
        return dinheiro(total)

    def total(self) -> Decimal:
        subtotal = self.subtotal()
        desconto = subtotal * (self._desconto_pct / Decimal("100"))
        return dinheiro(subtotal - desconto)

    def valor_desconto(self) -> Decimal:
        return dinheiro(self.subtotal() - self.total())

    def pagar(self, pagamento: Pagamento) -> None:
        self._exigir_aberta()
        if not self._itens:
            raise VendaVaziaError("Não é possível pagar uma venda sem itens.")

        valor_final = pagamento.calcular_valor_final(self.total())
        pagamento.validar(valor_final)

        for item in self._itens:
            if not item.produto.ativo:
                raise ProdutoInativoError(f"Produto '{item.produto.nome}' está inativo.")
            if not item.produto.estoque_disponivel(item.quantidade):
                raise EstoqueInsuficienteError(f"Estoque insuficiente para '{item.produto.nome}'.")
        for item in self._itens:
            item.produto.baixar_estoque(item.quantidade)

        self._pagamento = pagamento
        self._valor_final = valor_final
        self._mudar_status(StatusVenda.PAGA)

    def cancelar(self, usuario: Usuario, motivo: str) -> None:
        if not usuario.pode_cancelar_venda():
            raise PermissaoNegadaError("Usuário não tem permissão para cancelar venda.")
        motivo = motivo.strip()
        if not motivo:
            raise ValidacaoError("Motivo do cancelamento é obrigatório.")

        estava_paga = self._status == StatusVenda.PAGA
        self._mudar_status(StatusVenda.CANCELADA)

        if estava_paga:
            for item in self._itens:
                item.produto.devolver_estoque(item.quantidade)
        self._motivo_cancelamento = motivo
