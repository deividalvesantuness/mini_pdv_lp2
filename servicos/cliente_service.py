from typing import List

from dominio.cliente import Cliente
from repositorios.repositorio_cliente import RepositorioCliente


class ClienteService:

    def __init__(self, repositorio_cliente: RepositorioCliente):
        self._repositorio_cliente = repositorio_cliente

    def cadastrar_cliente(self, nome: str, cpf: str) -> Cliente:
        cliente = Cliente(nome=nome, cpf=cpf)
        self._repositorio_cliente.adicionar(cliente)
        self._repositorio_cliente.salvar()
        return cliente

    def editar_cliente(self, id: str, nome: str) -> Cliente:
        cliente = self._repositorio_cliente.buscar(id)
        cliente.alterar_nome(nome)
        self._repositorio_cliente.salvar()
        return cliente

    def listar_clientes(self) -> List[Cliente]:
        return self._repositorio_cliente.listar()
