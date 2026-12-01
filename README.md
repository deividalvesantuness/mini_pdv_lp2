Nome: Deivid Alves Antunes
matrícula: 	20250023753
Repositório: https://github.com/deividalvesantuness/mini_pdv_lp2

# Mini PDV

## Como rodar

Versões: o projeto foi feito e testado com Python 3.13 e Django 6.1.3. O `requirements.txt` fixa a versão do Django (`Django==6.1.3`). Como o Django 6 pede Python 3.12 ou mais novo, use essa versão do Python ou uma superior.

Crie o ambiente virtual e ative:

```
python -m venv .venv
```

Windows:

```
.venv\Scripts\activate
```

Linux/Mac:

```
source .venv/bin/activate
```

Instale e rode:

```
pip install -r requirements.txt
python manage.py runserver
```

Abra http://127.0.0.1:8000/ e entre com um dos logins:

| Perfil   | Login      | Senha         |
|----------|------------|---------------|
| Gerente  | `admin`    | `admin123`    |
| Operador | `operador` | `operador123` |

Na primeira vez que o sistema roda, ele cria esses dois usuários e dois produtos de exemplo (Caneta e Arroz) na pasta `dados/`.

para rodar os testes:

```
python -m unittest discover -s tests -t .
```

## Resumo do sistema

É um ponto de venda simples. O operador abre uma venda, adiciona produtos, aplica desconto e paga em Dinheiro, Pix ou Cartão. O gerente faz tudo isso e também cadastra produtos e usuários, repõe estoque, cancela vendas e vê os relatórios. O sistema não tem caixa, fiado nem produto com grade.

O código está dividido em quatro camadas:

- `dominio/`: as classes e as regras de negócio, em Python puro. Tem `Usuario` (com `Gerente` e `Operador`), `Produto` (com `ProdutoUnitario` e `ProdutoPorPeso`), `Pagamento` (com `Dinheiro`, `Pix` e `Cartao`), `Venda`, `ItemVenda` e `Cliente`. Os erros também ficam aqui e todos herdam de `DominioError`.
- `repositorios/`: lê e grava os dados em JSON, na pasta `dados/`. Tudo é carregado quando o sistema inicia.
- `servicos/`: só organiza o fluxo. Converte o texto dos formulários, busca os objetos, chama o domínio e salva. Não tem regra de negócio.
- `web/`: as views do Django. Elas só chamam os serviços e mostram a mensagem do erro quando acontece um `DominioError`. O HTML é puro, sem CSS. Não há banco de dados nem ORM, e a sessão fica num cookie assinado.

Todos os valores em dinheiro usam `Decimal`.

## Funcionalidades

A coluna "Além do CRUD" marca o que envolve regra de negócio ou interação entre classes. As outras são cadastro, edição e consulta simples.

| # | Funcionalidade | Serviço | Além do CRUD |
|---|----------------|---------|--------------|
| 1 | Entrar no sistema (login) e sair (logout) | `UsuarioService.login` | Sim: confere a senha e define o perfil |
| 2 | Menu e telas conforme o perfil (gerente ou operador) | `Usuario.pode_administrar` | Sim: depende do perfil |
| 3 | Listar vendas | `VendaService.listar_vendas` | Não |
| 4 | Abrir nova venda, com cliente opcional | `VendaService.nova_venda` | Sim: liga `Venda`, `Usuario` e `Cliente` |
| 5 | Ver o detalhe da venda (itens, subtotal, desconto, total e troco) | `VendaService.buscar_venda` | Não |
| 6 | Adicionar item à venda | `VendaService.adicionar_item` | Sim: confere produto ativo, quantidade e estoque |
| 7 | Remover item da venda | `VendaService.remover_item` | Sim: só com a venda aberta |
| 8 | Aplicar desconto | `VendaService.aplicar_desconto` | Sim: limite por perfil |
| 9 | Pagar em Dinheiro, Pix ou Cartão | `VendaService.pagar` | Sim: troco, 5% no Pix, bandeira, baixa de estoque e mudança de estado |
| 10 | Cancelar venda com motivo | `VendaService.cancelar` | Sim: só o gerente, devolve o estoque se estava paga |
| 11 | Listar produtos | `ProdutoService.listar_produtos` | Não |
| 12 | Cadastrar produto (unitário ou por peso) | `ProdutoService.cadastrar_produto` | Não |
| 13 | Editar nome e preço do produto | `ProdutoService.editar_produto` | Não |
| 14 | Ativar e desativar produto | `ProdutoService.ativar_produto`, `ProdutoService.desativar_produto` | Sim: produto inativo não vende |
| 15 | Repor estoque | `ProdutoService.repor_estoque` | Sim: quantidade inteira ou por peso, conforme o produto |
| 16 | Listar clientes | `ClienteService.listar_clientes` | Não |
| 17 | Cadastrar cliente | `ClienteService.cadastrar_cliente` | Não |
| 18 | Listar usuários | `UsuarioService.listar_usuarios` | Não |
| 19 | Cadastrar usuário (gerente ou operador) | `UsuarioService.cadastrar_usuario` | Não |
| 20 | Relatório do dia (vendas pagas, total faturado, canceladas) | `RelatorioService.relatorio_do_dia` | Sim: só o gerente e usa o estado das vendas |
| 21 | Relatório por forma de pagamento | `RelatorioService.relatorio_por_forma_pagamento` | Sim: só o gerente e soma por tipo de `Pagamento` |

São 21 funcionalidades, 12 delas além do CRUD. Existe também `ClienteService.editar_cliente`, que ainda não tem tela.

## Regras de negócio implementadas

| # | Regra | Onde |
|---|-------|------|
| 1 | O desconto tem limite por perfil. O gerente pode até 100% e o operador até o limite dele (10% por padrão). Desconto negativo é recusado. | `Venda.aplicar_desconto`, `Gerente.limite_desconto_pct`, `Operador.limite_desconto_pct` |
| 2 | Só o gerente cancela venda. | `Venda.cancelar`, `Gerente.pode_cancelar_venda`, `Operador.pode_cancelar_venda` |
| 3 | O cancelamento exige um motivo. | `Venda.cancelar` |
| 4 | A venda segue estas transições: ABERTA vai para PAGA ou CANCELADA, PAGA vai para CANCELADA, e CANCELADA é final. Item, desconto e pagamento só funcionam com a venda ABERTA. | `Venda._mudar_status`, `Venda._exigir_aberta`, `Venda.TRANSICOES` |
| 5 | Estoque insuficiente impede adicionar o item e pagar a venda. | `Venda.adicionar_item`, `Venda.pagar`, `ProdutoUnitario.baixar_estoque`, `ProdutoPorPeso.baixar_estoque` |
| 6 | Produto inativo não pode ser vendido. | `Venda.adicionar_item`, `Venda.pagar`, `Produto.desativar` |
| 7 | Produto por peso tem peso mínimo de 0,050 kg. Produto unitário só aceita quantidade inteira e positiva. | `ProdutoPorPeso.validar_quantidade`, `ProdutoUnitario.validar_quantidade` |
| 8 | Venda sem itens não pode ser paga. | `Venda.pagar` |
| 9 | Pagamento em dinheiro é recusado se o valor recebido for menor que o total. O troco é calculado. | `Dinheiro.validar`, `Dinheiro.troco` |
| 10 | O Pix tem 5% de desconto sobre o total. | `Pix.calcular_valor_final` |
| 11 | O cartão só aceita Visa ou Mastercard e não tem parcelas. | `Cartao.__init__`, `Cartao.BANDEIRAS_ACEITAS` |
| 12 | Pagar a venda baixa o estoque. Cancelar uma venda paga devolve o estoque. | `Venda.pagar`, `Venda.cancelar`, `Produto.baixar_estoque`, `Produto.devolver_estoque` |
| 13 | O login é único. | `RepositorioUsuario.adicionar` |
| 14 | O CPF é único e tem 11 dígitos. | `RepositorioCliente.adicionar`, `Cliente.__init__` |
| 15 | O item guarda o preço do momento em que foi adicionado. Se o mesmo produto for adicionado de novo, a quantidade é somada. | `ItemVenda.__init__`, `Venda.adicionar_item` |
| 16 | Produtos, usuários e relatórios só podem ser administrados por quem `pode_administrar`. | `ProdutoService._exigir_administrador`, `UsuarioService.cadastrar_usuario`, `RelatorioService._exigir_administrador` |
| 17 | A senha tem pelo menos 4 caracteres e é guardada com hash e salt. | `Usuario.__init__`, `Usuario.autenticar` |

## Regras identificadas, mas não implementadas

- Caixa: abertura, fechamento, sangria e divergência.
- Fiado e limite de crédito do cliente.
- Parcelamento e juros no cartão.
- `txid` do Pix.
- Produto com grade (tamanho, cor).
- Prazo máximo para cancelar uma venda.
- Histórico de compras do cliente.
- Alerta de estoque baixo.

## Situações de risco

**1. Dois operadores vendendo o último item ao mesmo tempo** (`Venda.pagar` / `ProdutoUnitario.baixar_estoque`)
- Situação: dois operadores pagam, ao mesmo tempo, vendas com o último item do estoque.
- Problema: `Venda.pagar` confere o estoque de todos os itens e só depois baixa. Não existe trava entre uma coisa e outra, então os dois pagamentos podem passar na conferência.
- Impacto: o estoque pode ficar negativo ou o mesmo item ser vendido duas vezes. Se o servidor rodar em mais de um processo, cada um tem a sua própria cópia dos dados, e o problema piora.
- Mitigação: o `baixar_estoque` confere de novo e levanta `EstoqueInsuficienteError`, o que evita boa parte dos casos. Falta uma trava (como `threading.Lock`) em volta do pagamento e rodar um processo só. Isso não está implementado.

**2. Escritas ao mesmo tempo nos arquivos JSON** (`RepositorioJSON.salvar`)
- Situação: duas requisições salvam o mesmo arquivo juntas.
- Problema: `salvar` reescreve o arquivo inteiro, sem trava e sem arquivo temporário.
- Impacto: o arquivo pode ficar misturado ou cortado. Se o sistema cair no meio da escrita, o JSON fica quebrado e o sistema não consegue iniciar.
- Mitigação: não está implementada. Uma saída simples seria gravar num arquivo temporário, trocar com `os.replace` e usar uma trava.

**3. Produto desativado depois de entrar na venda** (`Venda.pagar`), já resolvido no código
- Situação: o gerente desativa um produto que já está numa venda aberta.
- Problema: a venda poderia ser paga com um produto que não deveria mais ser vendido.
- Impacto: venda de produto indisponível.
- Mitigação: `Venda.pagar` confere se cada item está ativo antes de baixar o estoque e levanta `ProdutoInativoError`. Se algum item falhar, nada é baixado.

**4. Cancelamento de venda paga sem rastro** (`Venda.cancelar`)
- Situação: um gerente cancela uma venda que já estava paga.
- Problema: o estoque volta, mas a venda não guarda quem cancelou nem quando. Só o motivo fica salvo. Também não existe controle do dinheiro devolvido, porque o sistema não tem caixa.
- Impacto: um cancelamento indevido não pode ser auditado.
- Mitigação: guardar o usuário e a data do cancelamento na venda e registrar o estorno num caixa. Isso não está implementado.

**5. Usuário removido ou alterado continuando logado pelo cookie** (`UsuarioService.buscar_usuario`)
- situação: um usuário é removido ou muda de perfil, mas continua com a sessão aberta.
- Problema: a sessão é um cookie assinado com o id do usuário. O servidor não guarda as sessões e por isso não consegue encerrar uma sessão específica. O cookie vale até expirar (por padrão, 2 semanas no Django).
- Impacto: quem tiver o cookie continua com acesso, inclusive se ele for roubado.
- Mitigação parcial: a cada requisição, `_usuario_logado` busca o usuário de novo com `buscar_usuario`. Se ele não existir mais, a sessão conta como deslogada, e uma mudança de perfil vale na hora. O sistema ainda não tem tela para remover usuário. Falta diminuir o `SESSION_COOKIE_AGE`, o que não foi feito.
