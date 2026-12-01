from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, Optional

from dominio.enums import StatusVenda
from dominio.excecoes import ValidacaoError
from dominio.pagamento import Cartao, Dinheiro, Pagamento, Pix
from dominio.produto import ProdutoUnitario
from dominio.venda import ItemVenda, Venda
from repositorios.repositorio_cliente import RepositorioCliente
from repositorios.repositorio_json import RepositorioJSON
from repositorios.repositorio_produto import RepositorioProduto
from repositorios.repositorio_usuario import RepositorioUsuario


class RepositorioVenda(RepositorioJSON):

    def __init__(
        self,
        repositorio_usuario: RepositorioUsuario,
        repositorio_cliente: RepositorioCliente,
        repositorio_produto: RepositorioProduto,
        caminho: str = "dados/vendas.json",
    ):
        self._repositorio_usuario = repositorio_usuario
        self._repositorio_cliente = repositorio_cliente
        self._repositorio_produto = repositorio_produto
        super().__init__(caminho)

    def _para_dict(self, entidade: Venda) -> Dict[str, Any]:
        return {
            "id": entidade.id,
            "operador_id": entidade.operador.id,
            "cliente_id": entidade.cliente.id if entidade.cliente else None,
            "itens": [
                {
                    "produto_id": item.produto.id,
                    "quantidade": str(item.quantidade),
                    "preco_unitario": str(item.preco_unitario),
                }
                for item in entidade.itens
            ],
            "desconto_pct": str(entidade.desconto_pct),
            "status": entidade.status.value,
            "pagamento": self._pagamento_para_dict(entidade.pagamento),
            "valor_final": str(entidade.valor_final) if entidade.valor_final is not None else None,
            "criada_em": entidade.criada_em.isoformat(),
            "motivo_cancelamento": entidade.motivo_cancelamento,
        }

    def _de_dict(self, dados: Dict[str, Any]) -> Venda:
        operador = self._repositorio_usuario.buscar(dados["operador_id"])
        cliente = self._repositorio_cliente.buscar(dados["cliente_id"]) if dados["cliente_id"] else None

        itens = []
        for item_dados in dados["itens"]:
            produto = self._repositorio_produto.buscar(item_dados["produto_id"])
            quantidade = (
                int(item_dados["quantidade"])
                if isinstance(produto, ProdutoUnitario)
                else Decimal(item_dados["quantidade"])
            )
            itens.append(ItemVenda(produto, quantidade, Decimal(item_dados["preco_unitario"])))

        return Venda(
            operador=operador,
            cliente=cliente,
            id=dados["id"],
            itens=itens,
            desconto_pct=Decimal(dados["desconto_pct"]),
            status=StatusVenda(dados["status"]),
            pagamento=self._pagamento_de_dict(dados["pagamento"]),
            valor_final=Decimal(dados["valor_final"]) if dados["valor_final"] is not None else None,
            criada_em=datetime.fromisoformat(dados["criada_em"]),
            motivo_cancelamento=dados["motivo_cancelamento"],
        )

    @staticmethod
    def _pagamento_para_dict(pagamento: Optional[Pagamento]) -> Optional[Dict[str, Any]]:
        if pagamento is None:
            return None
        if isinstance(pagamento, Dinheiro):
            return {"tipo": "Dinheiro", "valor_recebido": str(pagamento.valor_recebido)}
        if isinstance(pagamento, Pix):
            return {"tipo": "Pix"}
        if isinstance(pagamento, Cartao):
            return {"tipo": "Cartao", "bandeira": pagamento.bandeira}
        raise ValidacaoError("Tipo de pagamento desconhecido.")

    @staticmethod
    def _pagamento_de_dict(dados: Optional[Dict[str, Any]]) -> Optional[Pagamento]:
        if dados is None:
            return None
        tipo = dados["tipo"]
        if tipo == "Dinheiro":
            return Dinheiro(Decimal(dados["valor_recebido"]))
        if tipo == "Pix":
            return Pix()
        if tipo == "Cartao":
            return Cartao(dados["bandeira"])
        raise ValidacaoError(f"Tipo de pagamento desconhecido: {tipo}")
