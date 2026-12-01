from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Optional, Union

from dominio.excecoes import EstoqueInsuficienteError, ProdutoInativoError, ValidacaoError
from dominio.valores import dinheiro, gerar_id

Quantidade = Union[int, Decimal]


class Produto(ABC):

    def __init__(self, nome: str, preco: Decimal, ativo: bool = True, id: Optional[str] = None):
        if not nome:
            raise ValidacaoError("Nome do produto não pode ser vazio.")
        preco = dinheiro(preco)
        if preco <= 0:
            raise ValidacaoError("Preço do produto deve ser maior que zero.")

        self._id = id or gerar_id()
        self._nome = nome
        self._preco = preco
        self._ativo = ativo

    @property
    def id(self) -> str:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def preco(self) -> Decimal:
        return self._preco

    @property
    def ativo(self) -> bool:
        return self._ativo

    def alterar_nome(self, nome: str) -> None:
        if not nome:
            raise ValidacaoError("Nome do produto não pode ser vazio.")
        self._nome = nome

    def alterar_preco(self, preco: Decimal) -> None:
        preco = dinheiro(preco)
        if preco <= 0:
            raise ValidacaoError("Preço do produto deve ser maior que zero.")
        self._preco = preco

    def ativar(self) -> None:
        self._ativo = True

    def desativar(self) -> None:
        self._ativo = False

    @abstractmethod
    def validar_quantidade(self, quantidade: Quantidade) -> None:
        ...

    @abstractmethod
    def estoque_disponivel(self, quantidade: Quantidade) -> bool:
        ...


    @abstractmethod
    def baixar_estoque(self, quantidade: Quantidade) -> None:
        ...


    @abstractmethod
    def devolver_estoque(self, quantidade: Quantidade) -> None:
        ...


    @abstractmethod
    def repor_estoque(self, quantidade: Quantidade) -> None:
        ...



class ProdutoUnitario(Produto):
    #produto de und int

    def __init__(
        self,
        nome: str,
        preco: Decimal,
        estoque: int = 0,
        ativo: bool = True,
        id: Optional[str] = None,
    ):
        super().__init__(nome, preco, ativo, id)
        if not isinstance(estoque, int) or estoque < 0:
            raise ValidacaoError("Estoque de produto unitário deve ser inteiro e não negativo.")
        self._estoque = estoque

    @property
    def estoque(self) -> int:
        return self._estoque

    def validar_quantidade(self, quantidade: Quantidade) -> None:
        if not isinstance(quantidade, int) or quantidade <= 0:
            raise ValidacaoError("Quantidade de produto unitário deve ser um inteiro positivo.")

    def estoque_disponivel(self, quantidade: Quantidade) -> bool:
        self.validar_quantidade(quantidade)
        return self._estoque >= quantidade

    def baixar_estoque(self, quantidade: Quantidade) -> None:
        self.validar_quantidade(quantidade)
        if not self._ativo:
            raise ProdutoInativoError(f"Produto '{self._nome}' está inativo.")
        if self._estoque < quantidade:
            raise EstoqueInsuficienteError(f"Estoque insuficiente para '{self._nome}'.")
        self._estoque -= quantidade

    def devolver_estoque(self, quantidade: Quantidade) -> None:
        self.validar_quantidade(quantidade)
        self._estoque += quantidade

    def repor_estoque(self, quantidade: Quantidade) -> None:
        if not isinstance(quantidade, int) or quantidade <= 0:
            raise ValidacaoError("Quantidade de reposição deve ser um inteiro positivo.")
        self._estoque += quantidade


class ProdutoPorPeso(Produto):
    #vendido por peso/ fracionado

    PESO_MINIMO = Decimal("0.050")

    def __init__(
        self,
        nome: str,
        preco: Decimal,
        estoque: Decimal = Decimal("0"),
        ativo: bool = True,
        id: Optional[str] = None,
    ):
        super().__init__(nome, preco, ativo, id)
        estoque = Decimal(str(estoque))
        if estoque < 0:
            raise ValidacaoError("Estoque de produto por peso não pode ser negativo.")
        self._estoque = estoque

    @property
    def estoque(self) -> Decimal:
        return self._estoque

    def validar_quantidade(self, quantidade: Quantidade) -> None:
        if Decimal(str(quantidade)) < self.PESO_MINIMO:
            raise ValidacaoError(f"Peso mínimo é {self.PESO_MINIMO} kg.")

    def estoque_disponivel(self, quantidade: Quantidade) -> bool:
        self.validar_quantidade(quantidade)
        return self._estoque >= Decimal(str(quantidade))

    def baixar_estoque(self, quantidade: Quantidade) -> None:
        self.validar_quantidade(quantidade)
        if not self._ativo:
            raise ProdutoInativoError(f"Produto '{self._nome}' está inativo.")
        peso = Decimal(str(quantidade))
        if self._estoque < peso:
            raise EstoqueInsuficienteError(f"Estoque insuficiente para '{self._nome}'.")
        self._estoque -= peso

    def devolver_estoque(self, quantidade: Quantidade) -> None:
        self.validar_quantidade(quantidade)
        self._estoque += Decimal(str(quantidade))

    def repor_estoque(self, quantidade: Quantidade) -> None:
        peso = Decimal(str(quantidade))
        if peso <= 0:
            raise ValidacaoError("Quantidade de reposição deve ser positiva.")
        self._estoque += peso
