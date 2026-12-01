from decimal import Decimal
from typing import Any, Dict

from dominio.excecoes import ValidacaoError
from dominio.produto import Produto, ProdutoPorPeso, ProdutoUnitario
from repositorios.repositorio_json import RepositorioJSON


class RepositorioProduto(RepositorioJSON):

    def __init__(self, caminho: str = "dados/produtos.json"):
        super().__init__(caminho)

    def _para_dict(self, entidade: Produto) -> Dict[str, Any]:
        return {
            "id": entidade.id,
            "tipo": "ProdutoUnitario" if isinstance(entidade, ProdutoUnitario) else "ProdutoPorPeso",
            "nome": entidade.nome,
            "preco": str(entidade.preco),
            "ativo": entidade.ativo,
            "estoque": entidade.estoque if isinstance(entidade, ProdutoUnitario) else str(entidade.estoque),
        }

    def _de_dict(self, dados: Dict[str, Any]) -> Produto:
        tipo = dados["tipo"]
        if tipo == "ProdutoUnitario":
            return ProdutoUnitario(
                nome=dados["nome"],
                preco=Decimal(dados["preco"]),
                estoque=dados["estoque"],
                ativo=dados["ativo"],
                id=dados["id"],
            )
        if tipo == "ProdutoPorPeso":
            return ProdutoPorPeso(
                nome=dados["nome"],
                preco=Decimal(dados["preco"]),
                estoque=Decimal(dados["estoque"]),
                ativo=dados["ativo"],
                id=dados["id"],
            )
        raise ValidacaoError(f"Tipo de produto desconhecido: {tipo}")
