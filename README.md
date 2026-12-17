# Validador de CNPJ alfanumérico

A partir de julho de 2026 o CNPJ pode ter letras (`12.ABC.345/01DE-35`), e validações do tipo `^\d{14}$` passam a recusar CNPJs válidos. Esta biblioteca Python valida os dois formatos com uma regra só.

## Demo

```
$ python -m cnpj_validator.cli "11.444.777/0001-61" "12.ABC.345/01DE-35" "11.222.333/0001-99"

┏━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ CNPJ informado     ┃ Formato      ┃ Status   ┃ Detalhe                                 ┃
┡━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ 11.444.777/0001-61 │ numerico     │ VÁLIDO   │ 11.444.777/0001-61                      │
│ 12.ABC.345/01DE-35 │ alfanumerico │ VÁLIDO   │ 12.ABC.345/01DE-35                      │
│ 11.222.333/0001-99 │ -            │ INVÁLIDO │ Dígitos verificadores inválidos:        │
│                    │              │          │ informado '99', calculado '81'.         │
└────────────────────┴──────────────┴──────────┴─────────────────────────────────────────┘
```

A CLI sai com código `1` quando algum CNPJ da lista é inválido, então serve para barrar uma importação num pipeline.

**Meu papel:** projeto individual: biblioteca, CLI e testes.

## Stack e como rodar

Python 3, [Rich](https://github.com/Textualize/rich) na CLI e pytest nos testes.

```bash
pip install -r requirements.txt
```

```bash
pytest -q
```

```bash
python -m cnpj_validator.cli "12.ABC.345/01DE-35"
```

Também aceita um arquivo com um CNPJ por linha: `python -m cnpj_validator.cli --arquivo lista.txt`.

Como biblioteca:

```python
from cnpj_validator import validar_cnpj

r = validar_cnpj("12.ABC.345/01DE-35")
r.valido    # True
r.formato   # "alfanumerico"
```

## Como funciona

O cálculo do dígito verificador não mudou com a reforma; mudou só quais caracteres entram na base. Cada caractere vale `ord(c) - 48` (dígitos continuam valendo 0–9, letras de A a Z valem 17–42). Como essa fórmula coincide com a antiga para dígitos, há **uma única função de DV** (pesos 2 a 9 da direita para a esquerda, módulo 11) para os dois formatos, sem `if numérico / else alfanumérico`.

## Resultado

- 9 testes em `tests/test_core.py`, todos passando, incluindo o exemplo oficial da reforma (`12.ABC.345/01DE-35`, DV `35`).
- Os testes também cobrem DV errado, tamanho inválido, letra minúscula (normalizada), sequência trivial (`00.000.000/0000-00`) e símbolo no lugar do DV.

## Limitações

- Confere só o formato e os dígitos verificadores. Não consulta a Receita Federal: um CNPJ "válido" aqui pode não existir ou estar inativo.
- Não está publicado no PyPI (não há `pyproject.toml`); para usar em outro projeto, copie o pacote `cnpj_validator/`.
- A CLI depende do Rich; a biblioteca em si (`core.py`) usa só a biblioteca padrão.
