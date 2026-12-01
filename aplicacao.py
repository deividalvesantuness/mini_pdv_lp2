from decimal import Decimal

from dominio.produto import ProdutoPorPeso, ProdutoUnitario
from dominio.usuario import Gerente, Operador
from repositorios.repositorio_cliente import RepositorioCliente
from repositorios.repositorio_produto import RepositorioProduto
from repositorios.repositorio_usuario import RepositorioUsuario
from repositorios.repositorio_venda import RepositorioVenda
from servicos.cliente_service import ClienteService
from servicos.produto_service import ProdutoService
from servicos.relatorio_service import RelatorioService
from servicos.usuario_service import UsuarioService
from servicos.venda_service import VendaService

repositorio_usuario = RepositorioUsuario("dados/usuarios.json")
repositorio_cliente = RepositorioCliente("dados/clientes.json")
repositorio_produto = RepositorioProduto("dados/produtos.json")
repositorio_venda = RepositorioVenda(
    repositorio_usuario, repositorio_cliente, repositorio_produto, "dados/vendas.json"
)

usuario_service = UsuarioService(repositorio_usuario)
cliente_service = ClienteService(repositorio_cliente)
produto_service = ProdutoService(repositorio_produto)
venda_service = VendaService(repositorio_venda, repositorio_produto, repositorio_cliente)
relatorio_service = RelatorioService(repositorio_venda)


def criar_dados_iniciais() -> None:
    """Cria um Gerente, um Operador e dois produtos de exemplo, se ainda não houver usuários."""
    if repositorio_usuario.listar():
        return

    gerente = Gerente(nome="Administrador", login="admin", senha="admin123")
    operador = Operador(nome="Operador", login="operador", senha="operador123")
    repositorio_usuario.adicionar(gerente)
    repositorio_usuario.adicionar(operador)
    repositorio_usuario.salvar()

    produto_unitario = ProdutoUnitario(nome="Caneta", preco=Decimal("2.50"), estoque=50)
    produto_peso = ProdutoPorPeso(nome="Arroz", preco=Decimal("6.00"), estoque=Decimal("20"))
    repositorio_produto.adicionar(produto_unitario)
    repositorio_produto.adicionar(produto_peso)
    repositorio_produto.salvar()
