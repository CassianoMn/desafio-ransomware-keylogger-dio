#!/usr/bin/env python3
"""Simulador educacional de ransomware.

O script cifra e restaura arquivos **somente** dentro de ``sandbox/vitima``.
A chave usada no laboratório fica em ``sandbox/chave_demo.key`` para que a
restauração seja possível. Em um ransomware real a chave não ficaria no
computador da vítima — e essa diferença é justamente um dos aprendizados.

Uso:
    python ransomware/simulador_ransomware.py cifrar
    python ransomware/simulador_ransomware.py cifrar --dry-run
    python ransomware/simulador_ransomware.py status
    python ransomware/simulador_ransomware.py decifrar
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

RAIZ = Path(__file__).resolve().parent.parent
SANDBOX = (RAIZ / "sandbox").resolve()
ALVO = (SANDBOX / "vitima").resolve()
CHAVE = SANDBOX / "chave_demo.key"
METADADOS = SANDBOX / "metadados_cifragem.json"
NOTA = ALVO / "LEIA_ISSO.txt"
EXTENSAO = ".locked"
NOMES_IGNORADOS = {"LEIA_ISSO.txt", "LEIA_ISSO.exemplo.txt"}


def rel(caminho: Path) -> str:
    """Caminho relativo à raiz do repositório, para logs mais limpos."""
    try:
        return caminho.relative_to(RAIZ).as_posix()
    except ValueError:
        return caminho.as_posix()


def garantir_sandbox(caminho: Path) -> Path:
    """Recusa qualquer operação fora de sandbox/."""
    resolvido = caminho.resolve()
    if resolvido != SANDBOX and SANDBOX not in resolvido.parents:
        raise SystemExit(f"[erro] Caminho fora do sandbox: {caminho}")
    return resolvido


def caminho_no_alvo(relativo: str) -> Path:
    """Resolve um caminho relativo e impede path traversal nos metadados."""
    destino = (ALVO / relativo).resolve()
    if destino == ALVO or ALVO in destino.parents:
        return destino
    raise ValueError(f"caminho fora de sandbox/vitima: {relativo}")


def sha256_bytes(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def listar_arquivos() -> list[Path]:
    """Lista arquivos regulares do alvo, sem seguir links simbólicos."""
    if not ALVO.exists():
        raise SystemExit(
            "[erro] sandbox/vitima não existe. Execute primeiro:\n"
            "  python ransomware/gerar_arquivos_teste.py --limpar"
        )

    arquivos: list[Path] = []
    for raiz, dirs, nomes in os.walk(ALVO, followlinks=False):
        # Não desce em diretórios que sejam links simbólicos.
        dirs[:] = [d for d in dirs if not (Path(raiz) / d).is_symlink()]
        for nome in nomes:
            caminho = Path(raiz) / nome
            if caminho.is_symlink() or not caminho.is_file():
                continue
            if caminho.name in NOMES_IGNORADOS or caminho.name.endswith(EXTENSAO):
                continue
            garantir_sandbox(caminho)
            arquivos.append(caminho)

    return sorted(arquivos, key=lambda p: p.as_posix())


def obter_chave() -> bytes:
    SANDBOX.mkdir(parents=True, exist_ok=True)
    if CHAVE.exists():
        return CHAVE.read_bytes()

    chave = Fernet.generate_key()
    CHAVE.write_bytes(chave)
    try:
        os.chmod(CHAVE, 0o600)
    except OSError:
        # No Windows as permissões POSIX são limitadas; o arquivo continua
        # dentro do sandbox e é ignorado pelo Git.
        pass
    print(f"[info] Chave de demonstração criada em {rel(CHAVE)}")
    return chave


def salvar_metadados(
    registros: list[dict[str, object]], status: str, iniciado_em: str
) -> None:
    metadados = {
        "aviso": (
            "Laboratório educacional. Não use este arquivo para atividades "
            "fora do sandbox."
        ),
        "iniciado_em": iniciado_em,
        "atualizado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": status,
        "alvo": rel(ALVO),
        "extensao": EXTENSAO,
        "arquivos": registros,
    }
    temporario = METADADOS.with_name(METADADOS.name + ".tmp")
    temporario.write_text(
        json.dumps(metadados, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temporario, METADADOS)


def criar_nota(quantidade: int) -> None:
    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    conteudo = f"""============================================================
  SIMULAÇÃO EDUCACIONAL DE RANSOMWARE — NÃO É UM ATAQUE REAL
============================================================

Data da simulação: {agora}
Arquivos de teste afetados: {quantidade}

Seus arquivos fictícios foram cifrados com criptografia simétrica
(Fernet/AES) pelo laboratório do Desafio DIO.

Para restaurar os arquivos, execute na raiz do projeto:

    python ransomware/simulador_ransomware.py decifrar

A chave deste laboratório está em:

    sandbox/chave_demo.key

Em um ransomware real:
- a chave NÃO ficaria no computador da vítima;
- os criminosos pediriam pagamento (geralmente em criptomoeda);
- os backups poderiam ter sido apagados ou cifrados também;
- não haveria garantia alguma de restauração após o pagamento.

Este laboratório não pede pagamento, não se espalha, não persiste no
sistema e não toca em nenhum arquivo fora de sandbox/.

Defesa é mais importante do que resgate: mantenha backups offline e
testados, atualize os sistemas, use MFA e treine as pessoas.
============================================================
"""
    NOTA.write_text(conteudo, encoding="utf-8")
    print(f"[info] Nota de resgate criada em {rel(NOTA)}")


def cifrar(dry_run: bool = False) -> int:
    garantir_sandbox(ALVO)

    if METADADOS.exists():
        raise SystemExit(
            "[erro] Já existe uma cifragem registrada em "
            f"{rel(METADADOS)}.\n"
            "Execute 'decifrar' antes de cifrar novamente."
        )

    if ALVO.exists() and any(ALVO.rglob(f"*{EXTENSAO}")):
        raise SystemExit(
            "[erro] Existem arquivos .locked sem metadados correspondentes.\n"
            "Para reiniciar o laboratório, execute:\n"
            "  python ransomware/gerar_arquivos_teste.py --limpar"
        )

    arquivos = listar_arquivos()
    if not arquivos:
        print("[aviso] Nenhum arquivo para cifrar. Gere os arquivos de teste.")
        return 1

    if dry_run:
        print(f"[dry-run] {len(arquivos)} arquivo(s) seriam cifrados:")
        for caminho in arquivos:
            print(f"  - {rel(caminho)}")
        print("\nNada foi alterado. Remova --dry-run para executar a simulação.")
        return 0

    fernet = Fernet(obter_chave())
    iniciado_em = datetime.now(timezone.utc).isoformat(timespec="seconds")
    registros: list[dict[str, object]] = []

    print(f"\n[início] Cifrando {len(arquivos)} arquivo(s) em {rel(ALVO)}/")
    try:
        for caminho in arquivos:
            dados = caminho.read_bytes()
            registro = {
                "original": caminho.relative_to(ALVO).as_posix(),
                "cifrado": caminho.relative_to(ALVO).as_posix() + EXTENSAO,
                "sha256_original": sha256_bytes(dados),
                "tamanho": len(dados),
            }

            destino = caminho.with_name(caminho.name + EXTENSAO)
            temporario = destino.with_name(destino.name + ".tmp")
            temporario.write_bytes(fernet.encrypt(dados))
            os.replace(temporario, destino)
            caminho.unlink()

            registros.append(registro)
            # Salva os metadados a cada arquivo para permitir restauração
            # mesmo se o processo for interrompido no meio.
            salvar_metadados(registros, "em_andamento", iniciado_em)
            print(f"  [cifrado] {rel(caminho)} -> {rel(destino)}")
    except OSError as exc:
        print(f"\n[erro] Falha durante a cifragem: {exc}", file=sys.stderr)
        print("[info] Os arquivos já cifrados podem ser restaurados com 'decifrar'.")
        return 1

    salvar_metadados(registros, "concluido", iniciado_em)
    criar_nota(len(registros))

    print(
        f"\n[ok] {len(registros)} arquivo(s) cifrado(s). "
        f"Metadados em {rel(METADADOS)}."
    )
    print("[ok] Simulação concluída. Nenhum arquivo fora de sandbox/ foi tocado.")
    return 0


def decifrar() -> int:
    garantir_sandbox(ALVO)

    if not METADADOS.exists():
        raise SystemExit(
            "[erro] Nenhuma cifragem registrada. "
            f"Esperado: {rel(METADADOS)}"
        )
    if not CHAVE.exists():
        raise SystemExit(
            f"[erro] Chave de demonstração ausente: {rel(CHAVE)}\n"
            "Sem a chave, a restauração não é possível — exatamente como em "
            "um ransomware real."
        )

    try:
        metadados = json.loads(METADADOS.read_text(encoding="utf-8"))
        fernet = Fernet(CHAVE.read_bytes())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        raise SystemExit(f"[erro] Não foi possível ler chave/metadados: {exc}")

    registros = metadados.get("arquivos", [])
    if not isinstance(registros, list):
        raise SystemExit("[erro] Formato de metadados inválido.")

    iniciado_em = str(
        metadados.get("iniciado_em")
        or datetime.now(timezone.utc).isoformat(timespec="seconds")
    )
    restantes: list[dict[str, object]] = [
        item for item in registros if isinstance(item, dict)
    ]
    restaurados = 0
    falhas: list[str] = []

    print(f"\n[início] Restaurando {len(registros)} arquivo(s)...")
    for registro in registros:
        if not isinstance(registro, dict):
            falhas.append("registro inválido nos metadados")
            continue

        try:
            original = caminho_no_alvo(str(registro["original"]))
            cifrado = caminho_no_alvo(str(registro["cifrado"]))
            hash_esperado = str(registro["sha256_original"])
        except (KeyError, ValueError) as exc:
            falhas.append(f"registro inválido: {exc}")
            continue

        if not cifrado.is_file():
            falhas.append(f"arquivo cifrado ausente: {registro['cifrado']}")
            continue

        try:
            dados = fernet.decrypt(cifrado.read_bytes())
        except InvalidToken:
            falhas.append(
                f"chave inválida ou arquivo corrompido: {registro['cifrado']}"
            )
            continue
        except OSError as exc:
            falhas.append(f"erro ao ler {registro['cifrado']}: {exc}")
            continue

        if sha256_bytes(dados) != hash_esperado:
            falhas.append(f"hash não confere: {registro['original']}")
            continue

        try:
            original.parent.mkdir(parents=True, exist_ok=True)
            temporario = original.with_name(original.name + ".restaurado.tmp")
            temporario.write_bytes(dados)
            os.replace(temporario, original)
            cifrado.unlink()
        except OSError as exc:
            falhas.append(f"erro ao restaurar {registro['original']}: {exc}")
            continue

        restaurados += 1
        restantes = [item for item in restantes if item is not registro]
        # Atualiza os metadados a cada sucesso para que uma nova tentativa
        # não tente restaurar novamente arquivos já concluídos.
        salvar_metadados(restantes, "em_restauracao", iniciado_em)
        print(f"  [restaurado] {rel(original)}")

    if falhas or restantes:
        salvar_metadados(restantes, "em_restauracao", iniciado_em)
        print("\n[atenção] Restauração parcial. Metadados foram mantidos.")
        for falha in falhas:
            print(f"  - {falha}")
        return 1

    if NOTA.exists():
        NOTA.unlink()
    METADADOS.unlink()

    print(
        f"\n[ok] {restaurados} arquivo(s) restaurado(s). "
        "Nota de resgate e metadados removidos."
    )
    print("[ok] Chave de demonstração mantida para novas execuções.")
    return 0


def status() -> int:
    print("Laboratório de ransomware — status")
    print(f"  Alvo:       {rel(ALVO)}/")
    print(f"  Chave demo: {'presente' if CHAVE.exists() else 'ausente'} ({rel(CHAVE)})")
    print(f"  Metadados:  {'presente' if METADADOS.exists() else 'ausente'}")

    if not METADADOS.exists():
        print("\nNenhuma cifragem registrada.")
        return 0

    try:
        metadados = json.loads(METADADOS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"\n[erro] Metadados ilegíveis: {exc}")
        return 1

    registros = metadados.get("arquivos", [])
    print(f"\n  Status:              {metadados.get('status', 'desconhecido')}")
    print(f"  Iniciado em:         {metadados.get('iniciado_em', '?')}")
    print(f"  Arquivos registrados: {len(registros) if isinstance(registros, list) else 0}")
    print(f"  Nota de resgate:     {'presente' if NOTA.exists() else 'ausente'}")

    if isinstance(registros, list):
        for registro in registros:
            if not isinstance(registro, dict):
                continue
            cifrado = ALVO / str(registro.get("cifrado", ""))
            estado = "ok" if cifrado.is_file() else "faltando"
            print(f"  - {registro.get('original')} -> {registro.get('cifrado')} [{estado}]")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Simulador educacional de ransomware. Opera somente em "
            "sandbox/vitima."
        )
    )
    subparsers = parser.add_subparsers(dest="comando", required=True)

    cifrar_parser = subparsers.add_parser("cifrar", help="Cifra os arquivos do alvo.")
    cifrar_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra o que seria feito sem alterar nenhum arquivo.",
    )
    subparsers.add_parser("decifrar", help="Restaura os arquivos a partir dos metadados.")
    subparsers.add_parser("status", help="Mostra o estado atual do laboratório.")

    args = parser.parse_args()

    try:
        if args.comando == "cifrar":
            return cifrar(dry_run=args.dry_run)
        if args.comando == "decifrar":
            return decifrar()
        if args.comando == "status":
            return status()
    except SystemExit:
        raise
    except Exception as exc:  # rede de segurança para não vazar stack trace
        print(f"[erro] {exc}", file=sys.stderr)
        return 1

    parser.error("Comando inválido.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
