from decimal import Decimal, InvalidOperation

from dominio.excecoes import ValidacaoError


def para_decimal(valor, campo: str) -> Decimal:
    #aceitar virgula pra decimal
    if valor is None:
        raise ValidacaoError(f"{campo} inválido.")

    texto = str(valor).strip().replace(",", ".")
    if not texto:
        raise ValidacaoError(f"{campo} inválido.")

    try:
        return Decimal(texto)
    except InvalidOperation:
        raise ValidacaoError(f"{campo} inválido.")


def para_inteiro(valor, campo: str) -> int:
    numero = para_decimal(valor, campo)
    if numero != numero.to_integral_value():
        raise ValidacaoError(f"{campo} inválido.")
    return int(numero)
