import hashlib
import secrets
from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Optional

from dominio.excecoes import ValidacaoError
from dominio.valores import gerar_id


class Usuario(ABC):
    """Usuário do sistema, com senha guardada como hash + salt (nunca em texto puro)."""

    def __init__(
        self,
        nome: str,
        login: str,
        senha: Optional[str] = None,
        id: Optional[str] = None,
        salt: Optional[str] = None,
        senha_hash: Optional[str] = None,
    ):
        if not nome:
            raise ValidacaoError("Nome do usuário não pode ser vazio.")
        if not login:
            raise ValidacaoError("Login do usuário não pode ser vazio.")

        self._id = id or gerar_id()
        self._nome = nome
        self._login = login

        if salt and senha_hash:
            self._salt = salt
            self._senha_hash = senha_hash
        else:
            if not senha or len(senha) < 4:
                raise ValidacaoError("Senha deve ter pelo menos 4 caracteres.")
            self._salt = secrets.token_hex(8)
            self._senha_hash = self._gerar_hash(senha, self._salt)

    @staticmethod
    def _gerar_hash(senha: str, salt: str) -> str:
        return hashlib.sha256((salt + senha).encode()).hexdigest()

    def autenticar(self, senha: str) -> bool:
        return self._gerar_hash(senha, self._salt) == self._senha_hash

    @property
    def id(self) -> str:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def login(self) -> str:
        return self._login

    @property
    def salt(self) -> str:
        return self._salt

    @property
    def senha_hash(self) -> str:
        return self._senha_hash

    @abstractmethod
    def limite_desconto_pct(self) -> Decimal:
        #admin livre e operador so 10% max
        ...

    @abstractmethod
    def pode_cancelar_venda(self) -> bool:
        #so admin
        ...

    @abstractmethod
    def pode_administrar(self) -> bool:
       #so admin
        ...


class Gerente(Usuario):
    #admin

    def limite_desconto_pct(self) -> Decimal:
        return Decimal("100")

    def pode_cancelar_venda(self) -> bool:
        return True

    def pode_administrar(self) -> bool:
        return True


class Operador(Usuario):

    def __init__(
        self,
        nome: str,
        login: str,
        senha: Optional[str] = None,
        limite_desconto: Decimal = Decimal("10"),
        id: Optional[str] = None,
        salt: Optional[str] = None,
        senha_hash: Optional[str] = None,
    ):
        super().__init__(nome, login, senha, id, salt, senha_hash)
        if limite_desconto < 0 or limite_desconto > 100:
            raise ValidacaoError("Limite de desconto deve estar entre 0 e 100.")
        self._limite_desconto = limite_desconto

    @property
    def limite_desconto(self) -> Decimal:
        return self._limite_desconto

    def limite_desconto_pct(self) -> Decimal:
        return self._limite_desconto

    def pode_cancelar_venda(self) -> bool:
        return False

    def pode_administrar(self) -> bool:
        return False
