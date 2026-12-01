from typing import Any, Dict

from dominio.cliente import Cliente
from dominio.excecoes import RegistroDuplicadoError
from repositorios.repositorio_json import RepositorioJSON


class RepositorioCliente(RepositorioJSON):

    def __init__(self, caminho: str = "dados/clientes.json"):
        super().__init__(caminho)

    def adicionar(self, entidade: Cliente) -> None:
        for existente in self._registros.values():
            if existente.cpf == entidade.cpf:
                raise RegistroDuplicadoError(f"CPF '{entidade.cpf}' já está cadastrado.")
        super().adicionar(entidade)

    def _para_dict(self, entidade: Cliente) -> Dict[str, Any]:
        return {"id": entidade.id, "nome": entidade.nome, "cpf": entidade.cpf}

    def _de_dict(self, dados: Dict[str, Any]) -> Cliente:
        return Cliente(nome=dados["nome"], cpf=dados["cpf"], id=dados["id"])
