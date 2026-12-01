from typing import List

from dominio.excecoes import AutenticacaoError, PermissaoNegadaError, ValidacaoError
from dominio.usuario import Gerente, Operador, Usuario
from repositorios.repositorio_usuario import RepositorioUsuario


class UsuarioService:

    def __init__(self, repositorio_usuario: RepositorioUsuario):
        self._repositorio_usuario = repositorio_usuario

    def login(self, login: str, senha: str) -> Usuario:
        for usuario in self._repositorio_usuario.listar():
            if usuario.login == login:
                if not usuario.autenticar(senha):
                    raise AutenticacaoError("Login ou senha inválidos.")
                return usuario
        raise AutenticacaoError("Login ou senha inválidos.")

    def buscar_usuario(self, id: str) -> Usuario:
        return self._repositorio_usuario.buscar(id)

    def cadastrar_usuario(self, solicitante: Usuario, tipo: str, nome: str, login: str, senha: str) -> Usuario:
        if not solicitante.pode_administrar():
            raise PermissaoNegadaError("Usuário não tem permissão para cadastrar usuários.")

        if tipo == "gerente":
            usuario = Gerente(nome=nome, login=login, senha=senha)
        elif tipo == "operador":
            usuario = Operador(nome=nome, login=login, senha=senha)
        else:
            raise ValidacaoError(f"Tipo de usuário desconhecido: {tipo}")

        self._repositorio_usuario.adicionar(usuario)
        self._repositorio_usuario.salvar()
        return usuario

    def listar_usuarios(self, solicitante: Usuario) -> List[Usuario]:
        if not solicitante.pode_administrar():
            raise PermissaoNegadaError("Usuário não tem permissão para listar usuários.")
        return self._repositorio_usuario.listar()
