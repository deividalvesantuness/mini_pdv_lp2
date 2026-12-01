from decimal import Decimal
from typing import Any, Dict

from dominio.excecoes import RegistroDuplicadoError, ValidacaoError
from dominio.usuario import Gerente, Operador, Usuario
from repositorios.repositorio_json import RepositorioJSON


class RepositorioUsuario(RepositorioJSON):

    def __init__(self, caminho: str = "dados/usuarios.json"):
        super().__init__(caminho)

    def adicionar(self, entidade: Usuario) -> None:
        for existente in self._registros.values():
            if existente.login == entidade.login:
                raise RegistroDuplicadoError(f"Login '{entidade.login}' já está cadastrado.")
        super().adicionar(entidade)

    def _para_dict(self, entidade: Usuario) -> Dict[str, Any]:
        dados: Dict[str, Any] = {
            "id": entidade.id,
            "tipo": "Gerente" if isinstance(entidade, Gerente) else "Operador",
            "nome": entidade.nome,
            "login": entidade.login,
            "salt": entidade.salt,
            "senha_hash": entidade.senha_hash,
        }
        if isinstance(entidade, Operador):
            dados["limite_desconto"] = str(entidade.limite_desconto)
        return dados

    def _de_dict(self, dados: Dict[str, Any]) -> Usuario:
        tipo = dados["tipo"]
        if tipo == "Gerente":
            return Gerente(
                nome=dados["nome"],
                login=dados["login"],
                id=dados["id"],
                salt=dados["salt"],
                senha_hash=dados["senha_hash"],
            )
        if tipo == "Operador":
            return Operador(
                nome=dados["nome"],
                login=dados["login"],
                limite_desconto=Decimal(dados["limite_desconto"]),
                id=dados["id"],
                salt=dados["salt"],
                senha_hash=dados["senha_hash"],
            )
        raise ValidacaoError(f"Tipo de usuário desconhecido: {tipo}")
