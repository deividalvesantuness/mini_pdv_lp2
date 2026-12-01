import uuid
from decimal import Decimal, ROUND_HALF_UP
from typing import Union


def dinheiro(valor: Union[Decimal, int, float, str]) -> Decimal:
    return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def gerar_id() -> str:
    return uuid.uuid4().hex[:8]
