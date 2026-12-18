#!/usr/bin/env python3
"""Keylogger educacional com escopo limitado à própria janela.

Diferentemente de um keylogger malicioso, este programa:

- captura teclas apenas quando a janela do laboratório está em foco;
- não instala hook global de teclado;
- não se esconde, não persiste e não inicia com o sistema;
- mostra aviso visível e exige consentimento antes de capturar;
- grava somente em ``sandbox/keylog.txt``;
- permite envio por e-mail apenas com opt-in explícito.

O objetivo é demonstrar o conceito de captura de teclas, o formato de um
log e os sinais que esse tipo de programa deixaria para a defesa.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SANDBOX = (RAIZ / "sandbox").resolve()
LOG_PADRAO = SANDBOX / "keylog.txt"

try:
    import tkinter as tk
    from tkinter import messagebox
except ImportError:  # pragma: no cover - depende da instalação local
    print(
        "[erro] Tkinter não está disponível nesta instalação do Python.\n"
        "No Windows, reinstale o Python marcando a opção 'tcl/tk and IDLE'.",
        file=sys.stderr,
    )
    raise SystemExit(1)


ESPECIAIS = {
    "space": "[ESPAÇO]",
    "Return": "[ENTER]",
    "KP_Enter": "[ENTER]",
    "BackSpace": "[BACKSPACE]",
    "Tab": "[TAB]",
    "Escape": "[ESC]",
    "Delete": "[DELETE]",
    "Insert": "[INSERT]",
    "Home": "[HOME]",
    "End": "[END]",
    "Prior": "[PAGE UP]",
    "Next": "[PAGE DOWN]",
    "Left": "[←]",
    "Right": "[→]",
    "Up": "[↑]",
    "Down": "[↓]",
    "Shift_L": "[SHIFT]",
    "Shift_R": "[SHIFT]",
    "Control_L": "[CTRL]",
    "Control_R": "[CTRL]",
    "Alt_L": "[ALT]",
    "Alt_R": "[ALT]",
    "Caps_Lock": "[CAPS LOCK]",
    "Num_Lock": "[NUM LOCK]",
}


def rel(caminho: Path) -> str:
    try:
        return caminho.relative_to(RAIZ).as_posix()
    except ValueError:
        return caminho.as_posix()


def validar_log(caminho: Path) -> Path:
    resolvido = caminho.resolve()
    if resolvido != SANDBOX and SANDBOX not in resolvido.parents:
        raise ValueError("O log precisa ficar dentro de sandbox/.")
    return resolvido


def descrever_tecla(event: tk.Event) -> str:
    """Converte um evento do Tk em um rótulo legível no log."""
    if event.keysym in ESPECIAIS:
        return ESPECIAIS[event.keysym]
    if event.char and event.char.isprintable() and event.char not in ("\r", "\n"):
        return event.char
    return f"[{event.keysym}]"


class Registrador:
    """Grava as teclas em um arquivo de texto dentro de sandbox/."""

    def __init__(self, caminho: Path) -> None:
        self.caminho = validar_log(caminho)
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self._arquivo = self.caminho.open("a", encoding="utf-8", buffering=1)
        self.inicio = datetime.now()
        self.total = 0
        self._fechado = False
        self._arquivo.write(
            f"\n=== SESSÃO {self.inicio:%Y-%m-%d %H:%M:%S} ===\n"
            "# Escopo: somente a janela do keylogger educacional.\n"
        )

    def registrar(self, rotulo: str) -> None:
        if self._fechado:
            return
        agora = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self._arquivo.write(f"[{agora}] {rotulo}\n")
        self._arquivo.flush()
        self.total += 1

    def fechar(self) -> None:
        if self._fechado:
            return
        self._arquivo.write(f"# Fim da sessão. Total: {self.total} tecla(s).\n")
        self._arquivo.close()
        self._fechado = True


class Aplicativo:
    def __init__(self, root: tk.Tk, auto_enviar: bool, segundos: int) -> None:
        self.root = root
        self.segundos = segundos
        self.registrador: Registrador | None = None
        self.capturando = False
        self.contador = 0

        self.consentimento = tk.BooleanVar(value=False)
        self.auto_enviar = tk.BooleanVar(value=auto_enviar)

        self._montar_interface()
        self.root.protocol("WM_DELETE_WINDOW", self.ao_fechar)

    def _montar_interface(self) -> None:
        self.root.title("Keylogger Educacional — escopo: janela")
        self.root.geometry("700x560")
        self.root.minsize(620, 480)

        frame = tk.Frame(self.root, padx=18, pady=16)
        frame.pack(fill="both", expand=True)

        titulo = tk.Label(
            frame,
            text="Keylogger educacional",
            font=("Segoe UI", 17, "bold"),
            anchor="w",
        )
        titulo.pack(fill="x")

        subtitulo = tk.Label(
            frame,
            text=(
                "Este programa captura apenas as teclas digitadas na caixa de "
                "texto abaixo. Não usa hook global, não se esconde e não "
                "persiste no sistema."
            ),
            justify="left",
            wraplength=640,
            fg="#334155",
            anchor="w",
        )
        subtitulo.pack(fill="x", pady=(4, 10))

        aviso = tk.Label(
            frame,
            text=(
                "⚠ Digite somente dados fictícios. Não use senhas, dados "
                "pessoais ou informações reais."
            ),
            justify="left",
            wraplength=640,
            fg="#b91c1c",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        )
        aviso.pack(fill="x", pady=(0, 10))

        self.texto = tk.Text(
            frame,
            height=9,
            width=76,
            font=("Consolas", 11),
            wrap="word",
            undo=True,
            relief="solid",
            borderwidth=1,
        )
        self.texto.pack(fill="both", expand=True)
        self.texto.bind("<KeyPress>", self.ao_pressionar)

        self.consentimento_check = tk.Checkbutton(
            frame,
            text=(
                "Entendi que este é um laboratório educacional e vou digitar "
                "apenas dados fictícios."
            ),
            variable=self.consentimento,
            anchor="w",
            justify="left",
            wraplength=640,
        )
        self.consentimento_check.pack(fill="x", pady=(10, 4))

        self.auto_check = tk.Checkbutton(
            frame,
            text=(
                "Ao parar, enviar o log por e-mail (opt-in; requer .env "
                "configurado)"
            ),
            variable=self.auto_enviar,
            anchor="w",
            justify="left",
            wraplength=640,
        )
        self.auto_check.pack(fill="x", pady=(0, 10))

        botoes = tk.Frame(frame)
        botoes.pack(fill="x")

        self.btn_iniciar = tk.Button(
            botoes,
            text="Iniciar captura",
            command=self.iniciar,
            bg="#047857",
            fg="white",
            activebackground="#065f46",
            activeforeground="white",
            padx=14,
            pady=6,
            relief="flat",
        )
        self.btn_iniciar.pack(side="left")

        self.btn_parar = tk.Button(
            botoes,
            text="Parar e salvar",
            command=self.parar,
            state="disabled",
            padx=14,
            pady=6,
            relief="flat",
        )
        self.btn_parar.pack(side="left", padx=(8, 0))

        self.status = tk.Label(
            frame,
            text="Aguardando consentimento para iniciar.",
            anchor="w",
            justify="left",
            wraplength=640,
            fg="#475569",
        )
        self.status.pack(fill="x", pady=(12, 0))

        dica = tk.Label(
            frame,
            text=(
                f"Log: {rel(LOG_PADRAO)}  •  "
                "Cada sessão é acrescentada ao final do arquivo."
            ),
            anchor="w",
            justify="left",
            wraplength=640,
            fg="#64748b",
            font=("Segoe UI", 9),
        )
        dica.pack(fill="x", pady=(4, 0))

    def iniciar(self) -> None:
        if self.capturando:
            return
        if not self.consentimento.get():
            messagebox.showwarning(
                "Consentimento necessário",
                "Marque a caixa de consentimento antes de iniciar a captura.",
            )
            return

        try:
            self.registrador = Registrador(LOG_PADRAO)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Erro ao abrir o log", str(exc))
            return

        self.capturando = True
        self.contador = 0
        self.texto.delete("1.0", "end")
        self.texto.focus_set()
        self.btn_iniciar.config(state="disabled")
        self.btn_parar.config(state="normal")
        self.consentimento_check.config(state="disabled")
        self.status.config(
            text=f"CAPTURANDO → {rel(LOG_PADRAO)} (0 teclas)",
            fg="#047857",
        )

        if self.segundos:
            self.root.after(self.segundos * 1000, self.parar)

    def ao_pressionar(self, event: tk.Event) -> None:
        if not self.capturando or self.registrador is None:
            return

        self.registrador.registrar(descrever_tecla(event))
        self.contador += 1
        self.status.config(
            text=f"CAPTURANDO → {rel(LOG_PADRAO)} ({self.contador} teclas)",
            fg="#047857",
        )
        return None

    def parar(self) -> None:
        if not self.capturando:
            return

        self.capturando = False
        total = 0
        if self.registrador is not None:
            total = self.registrador.total
            self.registrador.fechar()
            self.registrador = None

        self.btn_iniciar.config(state="normal")
        self.btn_parar.config(state="disabled")
        self.consentimento_check.config(state="normal")
        self.status.config(
            text=(
                f"Captura encerrada. {total} tecla(s) salva(s) em "
                f"{rel(LOG_PADRAO)}."
            ),
            fg="#1d4ed8",
        )

        if self.auto_enviar.get():
            self.enviar_email()

    def enviar_email(self) -> None:
        self.status.config(text="Enviando o log por e-mail...", fg="#b45309")
        self.root.update_idletasks()
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from enviar_log_email import enviar_log

            enviar_log(LOG_PADRAO, confirmar=True)
        except Exception as exc:  # a GUI precisa mostrar qualquer falha
            messagebox.showerror("Envio de e-mail", f"Falha ao enviar:\n{exc}")
            self.status.config(
                text="Captura salva; o envio de e-mail falhou.",
                fg="#b91c1c",
            )
        else:
            messagebox.showinfo(
                "Envio de e-mail",
                "Log enviado. Confira a caixa de destino configurada.",
            )
            self.status.config(text="Log enviado por e-mail.", fg="#047857")

    def ao_fechar(self) -> None:
        if self.capturando:
            self.parar()
        self.root.destroy()


def imprimir_banner() -> None:
    print("=" * 66)
    print(" KEYLOGGER EDUCACIONAL — ESCOPO LIMITADO À JANELA")
    print("=" * 66)
    print(" - Captura apenas teclas digitadas na janela deste programa.")
    print(" - Não usa hook global, não se esconde e não persiste.")
    print(" - Digite somente dados fictícios.")
    print(f" - Log: {rel(LOG_PADRAO)}")
    print(" - O envio por e-mail é opt-in e requer configuração SMTP.")
    print("=" * 66)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Keylogger educacional com escopo de janela."
    )
    parser.add_argument(
        "--auto-enviar",
        action="store_true",
        help="Marca por padrão a opção de enviar o log ao parar.",
    )
    parser.add_argument(
        "--segundos",
        type=int,
        default=0,
        help="Encerra a captura automaticamente após N segundos (0 = manual).",
    )
    args = parser.parse_args()

    if args.segundos < 0 or args.segundos > 300:
        parser.error("--segundos deve estar entre 0 e 300.")

    imprimir_banner()
    root = tk.Tk()
    Aplicativo(root, auto_enviar=args.auto_enviar, segundos=args.segundos)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
