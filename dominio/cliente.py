from typing import Optional

from dominio.excecoes import ValidacaoError
from dominio.valores import gerar_id


class Cliente:
    #cliente identificado por nome e CPF.

    def __init__(self, nome: str, cpf: str, id: Optional[str] = None):
        if not nome:
            raise ValidacaoError("Nome do cliente não pode ser vazio.")
        if not cpf.isdigit() or len(cpf) != 11:
            raise ValidacaoError("CPF deve ter 11 dígitos numéricos.")

        self._id = id or gerar_id()
        self._nome = nome
        self._cpf = cpf

    @property
    def id(self) -> str:
        return self._id

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def cpf(self) -> str:
        return self._cpf

    def alterar_nome(self, nome: str) -> None:
        if not nome:
            raise ValidacaoError("Nome do cliente não pode ser vazio.")
        self._nome = nome
