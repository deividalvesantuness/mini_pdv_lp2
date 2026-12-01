import json
import os
from typing import Any, Dict, List

from dominio.excecoes import RegistroNaoEncontradoError


class RepositorioJSON:

    def __init__(self, caminho: str):
        self._caminho = caminho
        self._registros: Dict[str, Any] = {}
        self._carregar()

    def _carregar(self) -> None:
        if not os.path.exists(self._caminho):
            return
        with open(self._caminho, "r", encoding="utf-8") as arquivo:
            lista = json.load(arquivo)
        for dados in lista:
            entidade = self._de_dict(dados)
            self._registros[entidade.id] = entidade

    def adicionar(self, entidade: Any) -> None:
        self._registros[entidade.id] = entidade

    def buscar(self, id: str) -> Any:
        if id not in self._registros:
            raise RegistroNaoEncontradoError(f"Registro '{id}' não encontrado.")
        return self._registros[id]

    def listar(self) -> List[Any]:
        return list(self._registros.values())

    def remover(self, id: str) -> None:
        if id not in self._registros:
            raise RegistroNaoEncontradoError(f"Registro '{id}' não encontrado.")
        del self._registros[id]

    def salvar(self) -> None:
        lista = [self._para_dict(entidade) for entidade in self._registros.values()]
        diretorio = os.path.dirname(self._caminho)
        if diretorio:
            os.makedirs(diretorio, exist_ok=True)
        with open(self._caminho, "w", encoding="utf-8") as arquivo:
            json.dump(lista, arquivo, indent=2, ensure_ascii=False)

    def _para_dict(self, entidade: Any) -> Dict[str, Any]:
        raise NotImplementedError

    def _de_dict(self, dados: Dict[str, Any]) -> Any:
        raise NotImplementedError
