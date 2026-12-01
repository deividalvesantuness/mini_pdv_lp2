from abc import ABC, abstractmethod
from decimal import Decimal

from dominio.excecoes import PagamentoRecusadoError, ValidacaoError
from dominio.valores import dinheiro


class Pagamento(ABC):


    @abstractmethod
    def calcular_valor_final(self, total: Decimal) -> Decimal:
        ...


    def validar(self, valor_final: Decimal) -> None:
        pass


class Dinheiro(Pagamento):
    #valor recebido e da o troco, valor recebido < valor da compra da erro

    def __init__(self, valor_recebido: Decimal):
        valor_recebido = dinheiro(valor_recebido)
        if valor_recebido <= 0:
            raise ValidacaoError("Valor recebido deve ser maior que zero.")
        self._valor_recebido = valor_recebido

    @property
    def valor_recebido(self) -> Decimal:
        return self._valor_recebido

    def calcular_valor_final(self, total: Decimal) -> Decimal:
        return dinheiro(total)

    def validar(self, valor_final: Decimal) -> None:
        if self._valor_recebido < valor_final:
            raise PagamentoRecusadoError("Valor recebido é menor que o valor final da venda.")

    def troco(self, valor_final: Decimal) -> Decimal:
        return dinheiro(self._valor_recebido - valor_final)


class Pix(Pagamento):
    #pix- 5% desc

    DESCONTO = Decimal("0.05")

    def calcular_valor_final(self, total: Decimal) -> Decimal:
        return dinheiro(total * (1 - self.DESCONTO))


class Cartao(Pagamento):

    BANDEIRAS_ACEITAS = ("Visa", "Mastercard")

    def __init__(self, bandeira: str):
        if bandeira not in self.BANDEIRAS_ACEITAS:
            raise ValidacaoError(f"Bandeira inválida. Aceitas: {', '.join(self.BANDEIRAS_ACEITAS)}.")
        self._bandeira = bandeira

    @property
    def bandeira(self) -> str:
        return self._bandeira

    def calcular_valor_final(self, total: Decimal) -> Decimal:
        return dinheiro(total)
