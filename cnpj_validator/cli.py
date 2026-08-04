"""
CLI de validação de CNPJ (numérico e alfanumérico), com Rich.

Uso:
    python -m cnpj_validator.cli 12.ABC.345/01DE-35
    python -m cnpj_validator.cli 11.444.777/0001-61 12345678000199
    python -m cnpj_validator.cli --arquivo lista_cnpjs.txt
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .core import formatar_cnpj, validar_cnpj

console = Console()


def _validar_lista(cnpjs: list[str]) -> int:
    """Valida uma lista de CNPJs e imprime uma tabela Rich. Retorna a
    quantidade de CNPJs inválidos (útil como exit code em pipelines/CI)."""
    tabela = Table(title="Validação de CNPJ — modelo atual e Reforma Tributária")
    tabela.add_column("CNPJ informado", style="cyan")
    tabela.add_column("Formato", style="magenta")
    tabela.add_column("Status", style="bold")
    tabela.add_column("Detalhe")

    invalidos = 0
    for cnpj in cnpjs:
        resultado = validar_cnpj(cnpj)
        if resultado.valido:
            status = "[green]VÁLIDO[/green]"
            detalhe = formatar_cnpj(resultado.cnpj_normalizado)
            formato = resultado.formato
        else:
            status = "[red]INVÁLIDO[/red]"
            detalhe = resultado.motivo
            formato = "-"
            invalidos += 1
        tabela.add_row(cnpj, formato, status, detalhe)

    console.print(tabela)
    return invalidos


def main() -> None:
    parser = argparse.ArgumentParser(description="Valida CNPJs numéricos e alfanuméricos (Reforma Tributária 2026).")
    parser.add_argument("cnpjs", nargs="*", help="Um ou mais CNPJs a validar.")
    parser.add_argument("--arquivo", type=Path, help="Arquivo .txt com um CNPJ por linha.")
    args = parser.parse_args()

    cnpjs = list(args.cnpjs)
    if args.arquivo:
        conteudo = args.arquivo.read_text(encoding="utf-8")
        cnpjs.extend(linha.strip() for linha in conteudo.splitlines() if linha.strip())

    if not cnpjs:
        console.print("[yellow]Nenhum CNPJ informado. Use --help para ver exemplos de uso.[/yellow]")
        sys.exit(1)

    invalidos = _validar_lista(cnpjs)
    sys.exit(1 if invalidos else 0)


if __name__ == "__main__":
    main()