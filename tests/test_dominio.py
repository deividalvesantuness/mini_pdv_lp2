import unittest
from decimal import Decimal

from dominio.enums import StatusVenda
from dominio.excecoes import (
    DescontoExcedidoError,
    EstoqueInsuficienteError,
    PagamentoRecusadoError,
    PermissaoNegadaError,
    ProdutoInativoError,
    TransicaoInvalidaError,
    ValidacaoError,
    VendaVaziaError,
)
from dominio.pagamento import Cartao, Dinheiro, Pix
from dominio.produto import ProdutoPorPeso, ProdutoUnitario
from dominio.usuario import Gerente, Operador
from dominio.venda import Venda


class TestUsuario(unittest.TestCase):
    def test_gerente_e_operador_tem_permissoes_diferentes(self):
        gerente = Gerente(nome="Ana", login="ana", senha="1234")
        operador = Operador(nome="Bia", login="bia", senha="1234")

        self.assertTrue(gerente.pode_cancelar_venda())
        self.assertTrue(gerente.pode_administrar())
        self.assertEqual(gerente.limite_desconto_pct(), Decimal("100"))

        self.assertFalse(operador.pode_cancelar_venda())
        self.assertFalse(operador.pode_administrar())
        self.assertEqual(operador.limite_desconto_pct(), Decimal("10"))

    def test_senha_nao_fica_em_texto_puro(self):
        usuario = Operador(nome="Bia", login="bia", senha="1234")
        self.assertNotEqual(usuario.senha_hash, "1234")

    def test_autenticar_funciona(self):
        usuario = Operador(nome="Bia", login="bia", senha="1234")
        self.assertTrue(usuario.autenticar("1234"))
        self.assertFalse(usuario.autenticar("errada"))


class TestProduto(unittest.TestCase):
    def test_produto_unitario_aceita_apenas_inteiro(self):
        produto = ProdutoUnitario(nome="Caneta", preco=Decimal("2.00"), estoque=10)
        produto.validar_quantidade(2)
        with self.assertRaises(ValidacaoError):
            produto.validar_quantidade(2.5)

    def test_produto_por_peso_exige_minimo(self):
        produto = ProdutoPorPeso(nome="Arroz", preco=Decimal("6.00"), estoque=Decimal("5"))
        produto.validar_quantidade(Decimal("0.050"))
        with self.assertRaises(ValidacaoError):
            produto.validar_quantidade(Decimal("0.049"))

    def test_baixar_estoque_alem_do_disponivel_levanta_erro(self):
        produto = ProdutoUnitario(nome="Caneta", preco=Decimal("2.00"), estoque=3)
        with self.assertRaises(EstoqueInsuficienteError):
            produto.baixar_estoque(5)

    def test_produto_inativo_levanta_erro_ao_baixar_estoque(self):
        produto = ProdutoUnitario(nome="Caneta", preco=Decimal("2.00"), estoque=10, ativo=False)
        with self.assertRaises(ProdutoInativoError):
            produto.baixar_estoque(1)


class TestPagamento(unittest.TestCase):
    def test_dinheiro_recusa_valor_menor(self):
        pagamento = Dinheiro(Decimal("5.00"))
        with self.assertRaises(PagamentoRecusadoError):
            pagamento.validar(Decimal("10.00"))

    def test_dinheiro_calcula_troco(self):
        pagamento = Dinheiro(Decimal("20.00"))
        self.assertEqual(pagamento.troco(Decimal("15.00")), Decimal("5.00"))

    def test_pix_aplica_desconto(self):
        pagamento = Pix()
        self.assertEqual(pagamento.calcular_valor_final(Decimal("100.00")), Decimal("95.00"))

    def test_cartao_nao_altera_valor(self):
        pagamento = Cartao("Visa")
        self.assertEqual(pagamento.calcular_valor_final(Decimal("50.00")), Decimal("50.00"))

    def test_cartao_recusa_bandeira_nao_aceita(self):
        with self.assertRaises(ValidacaoError):
            Cartao("Elo")

    def test_cartao_aceita_todas_as_bandeiras_aceitas(self):
        for bandeira in Cartao.BANDEIRAS_ACEITAS:
            self.assertEqual(Cartao(bandeira).bandeira, bandeira)


class TestVenda(unittest.TestCase):
    def setUp(self):
        self.gerente = Gerente(nome="Ana", login="ana", senha="1234")
        self.operador = Operador(nome="Bia", login="bia", senha="1234", limite_desconto=Decimal("10"))
        self.produto = ProdutoUnitario(nome="Caneta", preco=Decimal("2.00"), estoque=10)

    def test_item_repetido_soma_quantidade(self):
        venda = Venda(operador=self.operador)
        venda.adicionar_item(self.produto, 2)
        venda.adicionar_item(self.produto, 3)
        self.assertEqual(len(venda.itens), 1)
        self.assertEqual(venda.itens[0].quantidade, 5)

    def test_desconto_acima_do_limite_levanta_erro(self):
        venda = Venda(operador=self.operador)
        venda.adicionar_item(self.produto, 1)
        with self.assertRaises(DescontoExcedidoError):
            venda.aplicar_desconto(Decimal("20"), self.operador)

    def test_valor_desconto_e_subtotal_menos_total(self):
        venda = Venda(operador=self.operador)
        venda.adicionar_item(self.produto, 5)
        venda.aplicar_desconto(Decimal("10"), self.operador)
        self.assertEqual(venda.valor_desconto(), Decimal("1.00"))
        self.assertEqual(venda.subtotal() - venda.valor_desconto(), venda.total())

    def test_pagar_venda_vazia_levanta_erro(self):
        venda = Venda(operador=self.operador)
        with self.assertRaises(VendaVaziaError):
            venda.pagar(Dinheiro(Decimal("10.00")))

    def test_pagar_baixa_estoque_e_vira_paga(self):
        venda = Venda(operador=self.operador)
        venda.adicionar_item(self.produto, 3)
        venda.pagar(Dinheiro(Decimal("10.00")))
        self.assertEqual(venda.status, StatusVenda.PAGA)
        self.assertEqual(self.produto.estoque, 7)

    def test_pagar_duas_vezes_levanta_erro(self):
        venda = Venda(operador=self.operador)
        venda.adicionar_item(self.produto, 3)
        venda.pagar(Dinheiro(Decimal("10.00")))
        with self.assertRaises(TransicaoInvalidaError):
            venda.pagar(Dinheiro(Decimal("10.00")))

    def test_cancelar_venda_paga_devolve_estoque(self):
        venda = Venda(operador=self.operador)
        venda.adicionar_item(self.produto, 3)
        venda.pagar(Dinheiro(Decimal("10.00")))
        venda.cancelar(self.gerente, "cliente desistiu")
        self.assertEqual(venda.status, StatusVenda.CANCELADA)
        self.assertEqual(self.produto.estoque, 10)

    def test_operador_nao_cancela_venda(self):
        venda = Venda(operador=self.operador)
        venda.adicionar_item(self.produto, 1)
        with self.assertRaises(PermissaoNegadaError):
            venda.cancelar(self.operador, "motivo qualquer")

    def test_cancelar_sem_motivo_levanta_erro(self):
        venda = Venda(operador=self.operador)
        with self.assertRaises(ValidacaoError):
            venda.cancelar(self.gerente, "   ")

    def test_cancelada_e_final(self):
        venda = Venda(operador=self.operador)
        venda.cancelar(self.gerente, "desistiu")
        with self.assertRaises(TransicaoInvalidaError):
            venda.cancelar(self.gerente, "outro motivo")


if __name__ == "__main__":
    unittest.main()
