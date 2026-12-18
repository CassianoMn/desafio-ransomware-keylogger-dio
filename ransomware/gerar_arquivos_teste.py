#!/usr/bin/env python3
"""Gera arquivos fictícios para o laboratório de ransomware.

Este script escreve somente dentro de ``sandbox/vitima``. O objetivo é
fornecer dados descartáveis para demonstrar cifragem, detecção e restauração.
Nenhum dado real deve ser colocado aqui.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SANDBOX = (RAIZ / "sandbox").resolve()
ALVO = (SANDBOX / "vitima").resolve()

ARQUIVOS: dict[str, str] = {
    "notas_reuniao.txt": (
        "DADOS FICTÍCIOS — LABORATÓRIO DIO\n"
        "=================================\n\n"
        "Reunião de planejamento do projeto Exemplo.\n"
        "- Revisar o cronograma de entregas.\n"
        "- Validar o protótipo com o time de produto.\n"
        "- Agendar o treinamento de segurança da informação.\n"
        "- Lembrar: backups precisam ser testados, não apenas criados.\n\n"
        "Este arquivo não contém informações reais.\n"
    ),
    "clientes_ficticios.csv": (
        "id,nome,email,plano\n"
        "1,Ana Exemplo,ana.exemplo@example.com,Básico\n"
        "2,Bruno Exemplo,bruno.exemplo@example.com,Pro\n"
        "3,Carla Exemplo,carla.exemplo@example.com,Enterprise\n"
        "4,Diego Exemplo,diego.exemplo@example.com,Básico\n"
        "5,Elisa Exemplo,elisa.exemplo@example.com,Pro\n"
    ),
    "financeiro_ficticio.csv": (
        "data,descricao,valor\n"
        "2026-01-10,Assinatura fictícia de software,99.90\n"
        "2026-01-15,Consultoria fictícia,1500.00\n"
        "2026-02-01,Infraestrutura fictícia,320.50\n"
        "2026-02-10,Treinamento fictício,800.00\n"
    ),
    "projetos/ideias.md": (
        "# Ideias para o projeto fictício\n\n"
        "- Criar um painel de acompanhamento.\n"
        "- Automatizar a geração de relatórios.\n"
        "- Documentar o plano de continuidade de negócios.\n"
        "- Revisar permissões de acesso trimestralmente.\n\n"
        "> Conteúdo fictício usado apenas no laboratório.\n"
    ),
    "projetos/escopo.txt": (
        "ESCOPO FICTÍCIO\n"
        "===============\n\n"
        "Entregar uma prova de conceito com:\n"
        "1. Cadastro de itens de exemplo.\n"
        "2. Relatório simples em CSV.\n"
        "3. Rotina de backup e restauração documentada.\n"
        "4. Checklist de segurança antes da publicação.\n"
    ),
    "documentos/contrato_modelo.txt": (
        "CONTRATO FICTÍCIO — SEM VALOR LEGAL\n"
        "===================================\n\n"
        "Este documento existe apenas para simular um arquivo de escritório.\n"
        "Não contém cláusulas reais, assinaturas ou dados pessoais.\n"
    ),
    "backup_importante.txt": (
        "Este arquivo representa um backup que deveria estar fora do alcance\n"
        "do ransomware. Na vida real, a principal defesa é manter cópias\n"
        "offline, imutáveis e testadas (regra 3-2-1).\n\n"
        "No laboratório, ele será cifrado junto com os demais arquivos para\n"
        "demonstrar por que o backup precisa estar isolado.\n"
    ),
}


def validar_alvo() -> None:
    """Garante que o diretório de trabalho continua dentro de sandbox/."""
    if ALVO != SANDBOX and SANDBOX not in ALVO.parents:
        raise SystemExit("[erro] O alvo do laboratório saiu de sandbox/. Abortando.")


def limpar_alvo() -> None:
    """Remove apenas o conteúdo de sandbox/vitima."""
    validar_alvo()
    if ALVO.is_symlink() or ALVO.is_file():
        ALVO.unlink()
    elif ALVO.exists():
        shutil.rmtree(ALVO)
    ALVO.mkdir(parents=True, exist_ok=True)


def criar_arquivos(limpar: bool) -> int:
    validar_alvo()

    if limpar:
        limpar_alvo()

    ALVO.mkdir(parents=True, exist_ok=True)

    for relativo, conteudo in ARQUIVOS.items():
        destino = (ALVO / relativo).resolve()
        if destino != ALVO and ALVO not in destino.parents:
            raise SystemExit(f"[erro] Destino fora de sandbox/vitima: {relativo}")

        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding="utf-8")
        print(f"[ok] criado: {destino.relative_to(RAIZ).as_posix()}")

    print(
        f"\n{len(ARQUIVOS)} arquivos fictícios prontos em "
        f"{ALVO.relative_to(RAIZ).as_posix()}/"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Cria arquivos fictícios dentro de sandbox/vitima."
    )
    parser.add_argument(
        "--limpar",
        action="store_true",
        help="Apaga sandbox/vitima antes de recriar os arquivos.",
    )
    args = parser.parse_args()

    try:
        return criar_arquivos(limpar=args.limpar)
    except OSError as exc:
        print(f"[erro] Não foi possível criar os arquivos: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
