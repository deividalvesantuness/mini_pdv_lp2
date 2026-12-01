class DominioError(Exception):
    #exceção base para todos os erros de regra de negócio do domínio.
    pass


class ValidacaoError(DominioError):
    pass

class EstoqueInsuficienteError(DominioError):
    pass


class ProdutoInativoError(DominioError):
    #é chamada quando tenta vender c produto inativo
    pass


class TransicaoInvalidaError(DominioError):
    pass


class VendaVaziaError(DominioError):
    pass


class DescontoExcedidoError(DominioError):
    #desconto>desc permitido
    pass


class PagamentoRecusadoError(DominioError):
    pass


class AutenticacaoError(DominioError):
    #login invalido
    pass

class PermissaoNegadaError(DominioError):
    pass


class RegistroNaoEncontradoError(DominioError):
    pass


class RegistroDuplicadoError(DominioError):
    pass
    #evitar duplicaçao
