from typing import List

from dominio.excecoes import PermissaoNegadaError, ValidacaoError
from dominio.produto import Produto, ProdutoPorPeso, ProdutoUnitario
from dominio.usuario import Usuario
from repositorios.repositorio_produto import RepositorioProduto
from servicos.conversao import para_decimal, para_inteiro


class ProdutoService:


    def __init__(self, repositorio_produto: RepositorioProduto):
        self._repositorio_produto = repositorio_produto

    def cadastrar_produto(self, solicitante: Usuario, tipo: str, nome: str, preco, estoque) -> Produto:
        self._exigir_administrador(solicitante)

        preco = para_decimal(preco, "preço")
        if tipo == "unitario":
            produto = ProdutoUnitario(nome=nome, preco=preco, estoque=para_inteiro(estoque, "estoque"))
        elif tipo == "peso":
            produto = ProdutoPorPeso(nome=nome, preco=preco, estoque=para_decimal(estoque, "estoque"))
        else:
            raise ValidacaoError(f"Tipo de produto desconhecido: {tipo}")

        self._repositorio_produto.adicionar(produto)
        self._repositorio_produto.salvar()
        return produto

    def editar_produto(self, solicitante: Usuario, id: str, nome: str, preco) -> Produto:
        self._exigir_administrador(solicitante)
        produto = self._repositorio_produto.buscar(id)
        produto.alterar_nome(nome)
        produto.alterar_preco(para_decimal(preco, "preço"))
        self._repositorio_produto.salvar()
        return produto

    def ativar_produto(self, solicitante: Usuario, id: str) -> Produto:
        self._exigir_administrador(solicitante)
        produto = self._repositorio_produto.buscar(id)
        produto.ativar()
        self._repositorio_produto.salvar()
        return produto

    def desativar_produto(self, solicitante: Usuario, id: str) -> Produto:
        self._exigir_administrador(solicitante)
        produto = self._repositorio_produto.buscar(id)
        produto.desativar()
        self._repositorio_produto.salvar()
        return produto

    def repor_estoque(self, solicitante: Usuario, id: str, quantidade) -> Produto:
        self._exigir_administrador(solicitante)
        produto = self._repositorio_produto.buscar(id)
        quantidade = (
            para_inteiro(quantidade, "quantidade")
            if isinstance(produto, ProdutoUnitario)
            else para_decimal(quantidade, "quantidade")
        )
        produto.repor_estoque(quantidade)
        self._repositorio_produto.salvar()
        return produto

    def listar_produtos(self) -> List[Produto]:
        return self._repositorio_produto.listar()

    @staticmethod
    def _exigir_administrador(solicitante: Usuario) -> None:
        if not solicitante.pode_administrar():
            raise PermissaoNegadaError("Usuário não tem permissão para administrar produtos.")
