# Validador de CNPJ — Reforma Tributária (CNPJ Alfanumérico)

Biblioteca Python + CLI que valida CNPJ nos dois formatos que vão coexistir no
Brasil a partir de julho/2026:

- **Modelo atual**: 14 dígitos numéricos (`99.999.999/9999-99`)
- **Modelo alfanumérico** (Reforma Tributária): base e número de ordem podem
  conter letras maiúsculas A-Z além de números (`12.ABC.345/01DE-35`)

## Por que este projeto é relevante

Toda empresa que valida CNPJ de clientes/fornecedores no cadastro (bancos,
fintechs, ERPs, e-commerce, emissores de nota fiscal) precisa atualizar essa
validação antes dos primeiros CNPJs alfanuméricos serem emitidos. Regex do
tipo `^\d{14}$}` vai passar a rejeitar CNPJs válidos. Este projeto resolve
esse problema de forma testada e documentada.

## A decisão de design central

O cálculo do dígito verificador (DV) **não mudou** com a reforma — só mudou
quais caracteres podem aparecer na base do CNPJ. A Receita Federal definiu que
o valor de cada caractere para o cálculo é `ord(caractere) - 48`:

| Caractere | Valor         |
|-----------|---------------|
| `0`-`9`   | 0-9 (o próprio dígito) |
| `A`-`Z`   | 17-42         |

Como para dígitos esse valor coincide com o valor do próprio dígito, a
fórmula nova **generaliza** a fórmula antiga em vez de substituí-la. Por isso
a biblioteca tem **uma única função de cálculo de DV** (pesos cíclicos 2..9
da direita para a esquerda, módulo 11) que valida os dois formatos — sem
duplicar lógica em `if numerico / else alfanumerico`.

A implementação foi conferida manualmente contra o exemplo oficial da nota
técnica da reforma (`12.ABC.345/01DE-35`, somatórios 459 e 424) e está
coberta por testes automatizados (`tests/test_core.py`).

## Estrutura

```
cnpj-reforma-tributaria/
├── cnpj_validator/
│   ├── __init__.py
│   ├── core.py      # validação, cálculo de DV, formatação
│   └── cli.py        # CLI com Rich
├── tests/
│   └── test_core.py
├── requirements.txt
└── README.md
```

## Instalação

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Uso como biblioteca

```python
from cnpj_validator import validar_cnpj, formatar_cnpj

resultado = validar_cnpj("12.ABC.345/01DE-35")
print(resultado.valido)     # True
print(resultado.formato)    # "alfanumerico"

resultado = validar_cnpj("11.222.333/0001-99")
print(resultado.valido)     # False
print(resultado.motivo)     # explica o motivo da rejeição
```

## Uso via CLI

```bash
python -m cnpj_validator.cli "11.444.777/0001-61" "12.ABC.345/01DE-35"
python -m cnpj_validator.cli --arquivo lista_de_cnpjs.txt
```

A CLI imprime uma tabela colorida (Rich) e retorna exit code `1` se algum
CNPJ da lista for inválido — útil para usar em pipelines de CI/importação de
dados.

## Rodando os testes

```bash
pytest tests/ -v
```

## Próximos passos (ideias de evolução)

- Expor como API REST (FastAPI) para consumo por outros sistemas.
- Endpoint de geração de CNPJs de teste (numéricos e alfanuméricos) para
  ambientes de homologação — hoje ferramentas como `Faker` ainda não têm
  suporte ao formato alfanumérico.
- Cache/consulta cruzada com a API pública da Receita Federal para checar
  situação cadastral, não só o formato matemático do CNPJ.