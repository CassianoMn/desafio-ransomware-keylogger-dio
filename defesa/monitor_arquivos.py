#!/usr/bin/env python3
"""Monitor de integridade e indicadores para o laboratório.

Comandos:
    python defesa/monitor_arquivos.py baseline
    python defesa/monitor_arquivos.py verificar
    python defesa/monitor_arquivos.py indicadores

O baseline guarda hashes SHA-256 dos arquivos de ``sandbox/vitima``. Depois
da simulação de ransomware, ``verificar`` mostra o que mudou e
``indicadores`` procura sinais típicos (extensão .locked, nota de resgate,
metadados de cifragem). É uma versão didática de um FIM (File Integrity
Monitoring) e de uma regra de detecção.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SANDBOX = (RAIZ / "sandbox").resolve()
ALVO = (SANDBOX / "vitima").resolve()
BASELINE = SANDBOX / "baseline_integridade.json"
METADADOS = SANDBOX / "metadados_cifragem.json"
CHAVE = SANDBOX / "chave_demo.key"
EXTENSAO = ".locked"

NOTAS_CONHECIDAS = (
    "LEIA_ISSO.txt",
    "LEIA_ISSO.exemplo.txt",
    "COMO_RECUPERAR.txt",
    "README_RESTORE.txt",
    "DECRYPT_INSTRUCTIONS.txt",
)


def rel(caminho: Path) -> str:
    try:
        return caminho.relative_to(RAIZ).as_posix()
    except ValueError:
        return caminho.as_posix()


def garantir_alvo() -> None:
    if ALVO != SANDBOX and SANDBOX not in ALVO.parents:
        raise SystemExit("[erro] O alvo saiu de sandbox/. Abortando.")


def sha256(caminho: Path) -> str:
    digest = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            digest.update(bloco)
    return digest.hexdigest()


def coletar() -> dict[str, dict[str, object]]:
    garantir_alvo()
    if not ALVO.exists():
        raise SystemExit(
            "[erro] sandbox/vitima não existe. Gere os arquivos de teste primeiro."
        )

    arquivos: dict[str, dict[str, object]] = {}
    for raiz, dirs, nomes in os.walk(ALVO, followlinks=False):
        dirs[:] = [d for d in dirs if not (Path(raiz) / d).is_symlink()]
        for nome in nomes:
            caminho = Path(raiz) / nome
            if caminho.is_symlink() or not caminho.is_file():
                continue
            relativo = caminho.relative_to(ALVO).as_posix()
            arquivos[relativo] = {
                "sha256": sha256(caminho),
                "tamanho": caminho.stat().st_size,
            }
    return arquivos


def criar_baseline() -> int:
    arquivos = coletar()
    dados = {
        "criado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "alvo": rel(ALVO),
        "algoritmo": "sha256",
        "arquivos": arquivos,
    }
    BASELINE.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[ok] Baseline criado com {len(arquivos)} arquivo(s) em {rel(BASELINE)}")
    return 0


def carregar_baseline() -> dict[str, dict[str, object]]:
    if not BASELINE.exists():
        raise SystemExit(
            f"[erro] Baseline não encontrado: {rel(BASELINE)}\n"
            "Execute: python defesa/monitor_arquivos.py baseline"
        )
    try:
        dados = json.loads(BASELINE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"[erro] Baseline ilegível: {exc}")

    arquivos = dados.get("arquivos", {})
    if not isinstance(arquivos, dict):
        raise SystemExit("[erro] Formato de baseline inválido.")
    return arquivos


def verificar(falhar: bool = False) -> int:
    baseline = carregar_baseline()
    atual = coletar()

    alterados = sorted(
        nome
        for nome in baseline
        if nome in atual and baseline[nome].get("sha256") != atual[nome].get("sha256")
    )
    ausentes = sorted(nome for nome in baseline if nome not in atual)
    novos = sorted(nome for nome in atual if nome not in baseline)

    print("Verificação de integridade")
    print(f"  Baseline: {len(baseline)} arquivo(s)")
    print(f"  Agora:    {len(atual)} arquivo(s)")
    print()

    for nome in alterados:
        print(f"  [ALTERADO] {nome}")
    for nome in ausentes:
        print(f"  [AUSENTE]  {nome}")
    for nome in novos:
        print(f"  [NOVO]     {nome}")

    total = len(alterados) + len(ausentes) + len(novos)
    if total == 0:
        print("  Nenhuma alteração detectada.")
        return 0

    print(
        f"\nResumo: {len(alterados)} alterado(s), "
        f"{len(ausentes)} ausente(s), {len(novos)} novo(s)."
    )
    if falhar:
        return 1
    return 0


def indicadores(falhar: bool = False) -> int:
    garantir_alvo()
    achados: list[str] = []

    if not ALVO.exists():
        achados.append("sandbox/vitima não existe (pode ter sido apagado)")
    else:
        cifrados = sorted(ALVO.rglob(f"*{EXTENSAO}"))
        if cifrados:
            achados.append(
                f"{len(cifrados)} arquivo(s) com extensão suspeita {EXTENSAO}"
            )
            for caminho in cifrados[:10]:
                achados.append(f"  - {rel(caminho)}")
            if len(cifrados) > 10:
                achados.append(f"  ... e mais {len(cifrados) - 10} arquivo(s)")

        for nome in NOTAS_CONHECIDAS:
            nota = ALVO / nome
            if nota.exists():
                achados.append(f"nota de resgate encontrada: {rel(nota)}")

    if CHAVE.exists():
        achados.append(
            f"chave de demonstração presente: {rel(CHAVE)} "
            "(esperado no lab; anômalo em produção)"
        )
    if METADADOS.exists():
        achados.append(
            f"metadados de cifragem presentes: {rel(METADADOS)} "
            "(esperado no lab; anômalo em produção)"
        )

    print("Indicadores de ransomware no laboratório")
    if not achados:
        print("  Nenhum indicador encontrado.")
        return 0

    for achado in achados:
        print(f"  [!] {achado}")

    if falhar:
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Monitor de integridade e indicadores do laboratório."
    )
    subparsers = parser.add_subparsers(dest="comando", required=True)

    subparsers.add_parser("baseline", help="Registra hashes dos arquivos atuais.")
    verificar_parser = subparsers.add_parser(
        "verificar", help="Compara o estado atual com o baseline."
    )
    verificar_parser.add_argument(
        "--falhar",
        action="store_true",
        help="Retorna código 1 se houver diferenças (útil em automações).",
    )
    indicadores_parser = subparsers.add_parser(
        "indicadores", help="Procura sinais típicos de ransomware."
    )
    indicadores_parser.add_argument(
        "--falhar",
        action="store_true",
        help="Retorna código 1 se encontrar indicadores.",
    )

    args = parser.parse_args()

    try:
        if args.comando == "baseline":
            return criar_baseline()
        if args.comando == "verificar":
            return verificar(falhar=args.falhar)
        if args.comando == "indicadores":
            return indicadores(falhar=args.falhar)
    except SystemExit:
        raise
    except Exception as exc:
        print(f"[erro] {exc}", file=sys.stderr)
        return 1

    parser.error("Comando inválido.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
