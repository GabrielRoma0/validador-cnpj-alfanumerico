"""
Núcleo de validação de CNPJ — modelo numérico (atual) e alfanumérico (Reforma Tributária).

POR QUE UM ÚNICO ALGORITMO SERVE PARA OS DOIS FORMATOS
-------------------------------------------------------
O CNPJ sempre teve 14 posições: 12 caracteres de "base + ordem" e 2 dígitos
verificadores (DV). O que a Reforma Tributária muda é apenas QUAIS CARACTERES
podem aparecer nas 12 primeiras posições (agora A-Z além de 0-9). O cálculo do
DV em si — pesos cíclicos de 2 a 9 (da direita para a esquerda) e módulo 11 —
não mudou.

A Receita Federal definiu que o "valor para cálculo do DV" de qualquer
caractere é sempre `ord(caractere) - 48`:
    - dígitos '0'-'9'  -> ord 48-57  -> valor 0-9   (igual ao valor do dígito)
    - letras  'A'-'Z'  -> ord 65-90  -> valor 17-42

Como para dígitos esse valor coincide com o próprio dígito, a nova regra é uma
GENERALIZAÇÃO da regra antiga, não uma regra nova. Por isso este módulo tem
uma única função de cálculo de DV (`_calcular_dv`) que funciona para os dois
formatos — nada de "if numérico: ... else: ...” duplicando lógica.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from itertools import cycle

__all__ = [
    "limpar_cnpj",
    "validar_cnpj",
    "formatar_cnpj",
    "calcular_digitos_verificadores",
    "ResultadoValidacao",
]

# Regex para remover pontuação de exibição (., /, -) e espaços.
_RE_LIMPEZA = re.compile(r"[^0-9A-Za-z]")

# Sequências que matematicamente podem "passar" no módulo 11 mas nunca são
# emitidas de verdade pela Receita Federal (todos os caracteres iguais).
# Validadores de mercado (bancos, ERPs) sempre bloqueiam esses casos.
_SEQUENCIAS_INVALIDAS = {c * 14 for c in "0123456789"}


def limpar_cnpj(cnpj: str) -> str:
    """Remove pontuação/espaços e normaliza para maiúsculas.

    '12.ABC.345/01DE-35' -> '12ABC34501DE35'
    """
    return _RE_LIMPEZA.sub("", cnpj or "").upper()


def _valor_caractere(c: str) -> int:
    """Valor numérico de um caractere para o cálculo do DV (ord(c) - 48)."""
    return ord(c) - 48


def _calcular_dv(sequencia: str) -> int:
    """Calcula um dígito verificador a partir de uma sequência de 12 ou 13
    caracteres, aplicando pesos cíclicos 2..9 da direita para a esquerda.

    Regra oficial: resto = soma % 11; DV = 0 se resto < 2, senão 11 - resto.
    """
    pesos = cycle(range(2, 10))  # 2,3,4,5,6,7,8,9,2,3,4,5,...
    soma = sum(_valor_caractere(char) * peso for char, peso in zip(reversed(sequencia), pesos))
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


def calcular_digitos_verificadores(base: str) -> tuple[int, int]:
    """Recebe os 12 primeiros caracteres (base + ordem) e devolve (DV1, DV2).

    Aceita tanto base 100% numérica (formato atual) quanto alfanumérica
    (formato pós-reforma) — é a mesma conta nos dois casos.
    """
    base = limpar_cnpj(base)
    if len(base) != 12:
        raise ValueError("A base do CNPJ (sem os DVs) deve ter 12 caracteres.")
    if not all(c.isdigit() or ("A" <= c <= "Z") for c in base):
        raise ValueError("A base do CNPJ só pode conter dígitos 0-9 e letras A-Z maiúsculas.")

    dv1 = _calcular_dv(base)
    dv2 = _calcular_dv(base + str(dv1))
    return dv1, dv2


@dataclass
class ResultadoValidacao:
    valido: bool
    motivo: str
    cnpj_normalizado: str | None = None
    formato: str | None = None  # "numerico" | "alfanumerico"


def validar_cnpj(cnpj: str) -> ResultadoValidacao:
    """Valida um CNPJ (numérico ou alfanumérico), com o motivo em caso de erro.

    Regras de negócio aplicadas, na ordem:
    1. Estrutura: exatamente 14 caracteres após limpeza.
    2. Composição: 12 primeiros = [0-9A-Z], 2 últimos = dígitos.
    3. Sequência trivial (00000000000000 etc.) é sempre rejeitada.
    4. Dígitos verificadores batem com o cálculo.
    """
    limpo = limpar_cnpj(cnpj)

    if len(limpo) != 14:
        return ResultadoValidacao(False, f"CNPJ deve ter 14 caracteres, recebido {len(limpo)}.")

    base, dv_informado = limpo[:12], limpo[12:]

    if not dv_informado.isdigit():
        return ResultadoValidacao(False, "Os 2 últimos caracteres (DV) devem ser dígitos numéricos.")

    if not all(c.isdigit() or ("A" <= c <= "Z") for c in base):
        return ResultadoValidacao(False, "A base (12 primeiros caracteres) contém símbolo inválido.")

    if limpo in _SEQUENCIAS_INVALIDAS:
        return ResultadoValidacao(False, "Sequência trivial (todos os dígitos iguais) não é um CNPJ real.")

    dv1, dv2 = calcular_digitos_verificadores(base)
    esperado = f"{dv1}{dv2}"

    if dv_informado != esperado:
        return ResultadoValidacao(
            False,
            f"Dígitos verificadores inválidos: informado '{dv_informado}', calculado '{esperado}'.",
        )

    formato = "numerico" if base.isdigit() else "alfanumerico"
    return ResultadoValidacao(True, "CNPJ válido.", cnpj_normalizado=limpo, formato=formato)


def formatar_cnpj(cnpj: str) -> str:
    """Formata um CNPJ limpo de 14 caracteres no padrão XX.XXX.XXX/XXXX-XX."""
    limpo = limpar_cnpj(cnpj)
    if len(limpo) != 14:
        raise ValueError("CNPJ precisa ter 14 caracteres para ser formatado.")
    return f"{limpo[0:2]}.{limpo[2:5]}.{limpo[5:8]}/{limpo[8:12]}-{limpo[12:14]}"