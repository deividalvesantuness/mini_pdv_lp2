import os
import tempfile
import unittest
from decimal import Decimal

from dominio.excecoes import AutenticacaoError, PermissaoNegadaError
from dominio.produto import ProdutoUnitario
from dominio.usuario import Gerente, Operador
from repositorios.repositorio_cliente import RepositorioCliente
from repositorios.repositorio_produto import RepositorioProduto
from repositorios.repositorio_usuario import RepositorioUsuario
from repositorios.repositorio_venda import RepositorioVenda
from servicos.produto_service import ProdutoService
from servicos.relatorio_service import RelatorioService
from servicos.usuario_service import UsuarioService
from servicos.venda_service import VendaService


class TestServicos(unittest.TestCase):
    def setUp(self):
        self.diretorio_temporario = tempfile.TemporaryDirectory()
        self.addCleanup(self.diretorio_temporario.cleanup)

        self.caminho_usuarios = os.path.join(self.diretorio_temporario.name, "usuarios.json")
        self.caminho_clientes = os.path.join(self.diretorio_temporario.name, "clientes.json")
        self.caminho_produtos = os.path.join(self.diretorio_temporario.name, "produtos.json")
        self.caminho_vendas = os.path.join(self.diretorio_temporario.name, "vendas.json")

        self.repositorio_usuario = RepositorioUsuario(self.caminho_usuarios)
        self.repositorio_cliente = RepositorioCliente(self.caminho_clientes)
        self.repositorio_produto = RepositorioProduto(self.caminho_produtos)
        self.repositorio_venda = RepositorioVenda(
            self.repositorio_usuario, self.repositorio_cliente, self.repositorio_produto, self.caminho_vendas
        )

        self.gerente = Gerente(nome="Ana", login="ana", senha="1234")
        self.operador = Operador(nome="Bia", login="bia", senha="1234")
        self.repositorio_usuario.adicionar(self.gerente)
        self.repositorio_usuario.adicionar(self.operador)
        self.repositorio_usuario.salvar()

    def test_venda_paga_persiste_estoque_novo_ao_recarregar(self):
        produto = ProdutoUnitario(nome="Caneta", preco=Decimal("2.00"), estoque=10)
        self.repositorio_produto.adicionar(produto)
        self.repositorio_produto.salvar()

        venda_service = VendaService(self.repositorio_venda, self.repositorio_produto, self.repositorio_cliente)
        venda = venda_service.nova_venda(self.operador)
        venda_service.adicionar_item(venda.id, produto.id, 3)
        venda_service.pagar(venda.id, "dinheiro", valor_recebido=Decimal("10.00"))

        repositorio_produto_recarregado = RepositorioProduto(self.caminho_produtos)
        produto_recarregado = repositorio_produto_recarregado.buscar(produto.id)
        self.assertEqual(produto_recarregado.estoque, 7)

    def test_operador_nao_cadastra_produto(self):
        produto_service = ProdutoService(self.repositorio_produto)
        with self.assertRaises(PermissaoNegadaError):
            produto_service.cadastrar_produto(self.operador, "unitario", "Lapis", Decimal("1.00"), 10)

    def test_relatorio_so_para_gerente(self):
        relatorio_service = RelatorioService(self.repositorio_venda)
        with self.assertRaises(PermissaoNegadaError):
            relatorio_service.relatorio_do_dia(self.operador)

        relatorio = relatorio_service.relatorio_do_dia(self.gerente)
        self.assertEqual(relatorio["quantidade_pagas"], 0)

    def test_login_com_senha_errada_levanta_erro(self):
        usuario_service = UsuarioService(self.repositorio_usuario)
        with self.assertRaises(AutenticacaoError):
            usuario_service.login("bia", "errada")


if __name__ == "__main__":
    unittest.main()
