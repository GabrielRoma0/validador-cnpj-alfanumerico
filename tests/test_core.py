"""
Testes do validador de CNPJ.

Casos cobertos:
- CNPJ numérico válido (formato atual)
- CNPJ alfanumérico válido (exemplo oficial da Reforma Tributária)
- Formatos inválidos (tamanho errado, símbolo errado, sequência trivial)
- DV errado (numérico e alfanumérico)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cnpj_validator import calcular_digitos_verificadores, formatar_cnpj, validar_cnpj


def test_cnpj_numerico_valido():
    # Exemplo clássico usado em documentação da Receita Federal / SERPRO
    resultado = validar_cnpj("11.444.777/0001-61")
    assert resultado.valido, resultado.motivo
    assert resultado.formato == "numerico"


def test_cnpj_alfanumerico_valido_exemplo_oficial():
    # Exemplo fictício do Ofício/Nota Técnica da Reforma Tributária:
    # base "12ABC34501DE" -> DV1=3, DV2=5
    resultado = validar_cnpj("12.ABC.345/01DE-35")
    assert resultado.valido, resultado.motivo
    assert resultado.formato == "alfanumerico"


def test_calculo_dv_bate_com_exemplo_oficial():
    dv1, dv2 = calcular_digitos_verificadores("12ABC34501DE")
    assert (dv1, dv2) == (3, 5)


def test_cnpj_alfanumerico_dv_errado_e_invalido():
    resultado = validar_cnpj("12.ABC.345/01DE-99")
    assert not resultado.valido


def test_cnpj_tamanho_invalido():
    resultado = validar_cnpj("123")
    assert not resultado.valido
    assert "14 caracteres" in resultado.motivo


def test_cnpj_com_letra_minuscula_e_normalizado():
    # letras minúsculas devem ser aceitas na entrada e normalizadas
    resultado = validar_cnpj("12.abc.345/01de-35")
    assert resultado.valido


def test_sequencia_trivial_e_invalida():
    resultado = validar_cnpj("00.000.000/0000-00")
    assert not resultado.valido
    assert "trivial" in resultado.motivo


def test_dv_com_simbolo_letra_e_invalido():
    # os 2 últimos caracteres nunca podem ser letras
    resultado = validar_cnpj("12.ABC.345/01DE-3A")
    assert not resultado.valido


def test_formatar_cnpj():
    assert formatar_cnpj("12ABC34501DE35") == "12.ABC.345/01DE-35"