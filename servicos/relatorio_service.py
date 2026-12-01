from datetime import date
from decimal import Decimal
from typing import Dict, Optional

from dominio.enums import StatusVenda
from dominio.excecoes import PermissaoNegadaError
from dominio.pagamento import Cartao, Dinheiro, Pix
from dominio.usuario import Usuario
from dominio.valores import dinheiro
from repositorios.repositorio_venda import RepositorioVenda


class RelatorioService:

    def __init__(self, repositorio_venda: RepositorioVenda):
        self._repositorio_venda = repositorio_venda

    def relatorio_do_dia(self, solicitante: Usuario, data: Optional[date] = None) -> Dict:
        self._exigir_administrador(solicitante)
        data = data or date.today()
        vendas_do_dia = [v for v in self._repositorio_venda.listar() if v.criada_em.date() == data]
        pagas = [v for v in vendas_do_dia if v.status == StatusVenda.PAGA]
        canceladas = [v for v in vendas_do_dia if v.status == StatusVenda.CANCELADA]
        total_faturado = sum((v.valor_final for v in pagas), Decimal("0"))

        return {
            "quantidade_pagas": len(pagas),
            "total_faturado": dinheiro(total_faturado),
            "quantidade_canceladas": len(canceladas),
        }

    def relatorio_por_forma_pagamento(self, solicitante: Usuario, data: Optional[date] = None) -> Dict[str, Decimal]:
        self._exigir_administrador(solicitante)
        data = data or date.today()
        pagas = [
            v
            for v in self._repositorio_venda.listar()
            if v.status == StatusVenda.PAGA and v.criada_em.date() == data
        ]

        totais = {"Dinheiro": Decimal("0"), "Pix": Decimal("0"), "Cartao": Decimal("0")}
        for venda in pagas:
            if isinstance(venda.pagamento, Dinheiro):
                totais["Dinheiro"] += venda.valor_final
            elif isinstance(venda.pagamento, Pix):
                totais["Pix"] += venda.valor_final
            elif isinstance(venda.pagamento, Cartao):
                totais["Cartao"] += venda.valor_final

        return {chave: dinheiro(valor) for chave, valor in totais.items()}

    @staticmethod
    def _exigir_administrador(solicitante: Usuario) -> None:
        if not solicitante.pode_administrar():
            raise PermissaoNegadaError("Usuário não tem permissão para ver relatórios.")
