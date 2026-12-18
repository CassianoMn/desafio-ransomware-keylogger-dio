# Como publicar no GitHub

Checklist e comandos para transformar esta pasta em um repositório público.

## 1. Antes de publicar

- [ ] Revise se `.env` não existe ou está fora do Git (use apenas `.env.example`).
- [ ] Confirme que `sandbox/` não contém dados reais.
- [ ] Leia o README e ajuste o texto para contar a sua jornada.
- [ ] Se quiser, adicione screenshots em `images/` seguindo `images/README.md`.
- [ ] Rode `.\demo.ps1` uma última vez para confirmar que tudo funciona.
- [ ] Verifique o conteúdo que será versionado:

```powershell
git status
git ls-files | Select-String -Pattern "\.env"
```

O comando deve listar apenas `.env.example`, nunca `.env`.

## 2. Inicializar o repositório local

```powershell
git init
git add .
git commit -m "feat: laboratorio educacional de ransomware e keylogger"
git branch -M main
```

Se o Git reclamar de identidade não configurada:

```powershell
git config user.name "Seu Nome"
git config user.email "seu-email@users.noreply.github.com"
```

## 3. Criar o repositório remoto

### Opção A — GitHub CLI (`gh`)

```powershell
gh auth login
gh repo create desafio-ransomware-keylogger-dio --public --source=. --remote=origin --push
```

### Opção B — pelo site do GitHub

1. Crie um repositório público chamado `desafio-ransomware-keylogger-dio`
   **sem** inicializar com README, `.gitignore` ou licença.
2. Copie a URL do repositório e execute:

```powershell
git remote add origin https://github.com/SEU_USUARIO/desafio-ransomware-keylogger-dio.git
git push -u origin main
```

## 4. Descrição e tópicos sugeridos

**Descrição:**

> Laboratório educacional em Python: simulador de ransomware com restauração,
> keylogger com escopo de janela, envio de log por e-mail com opt-in e monitor
> de integridade. Foco em detecção e defesa.

**Tópicos:** `cybersecurity`, `python`, `dio`, `ransomware-simulation`,
`keylogger`, `defesa`, `seguranca-da-informacao`, `file-integrity`,
`educational-project`.

## 5. Depois de publicar

- Confira se o README renderizou as imagens e os diagramas Mermaid.
- Adicione o link do repositório na sua entrega do desafio na DIO.
- Se fizer melhorias, use commits pequenos e descritivos.
- Nunca faça commit de credenciais, logs reais ou dados de terceiros.

## 6. Atualizações futuras

```powershell
git add .
git commit -m "docs: adiciona capturas de tela do laboratorio"
git push
```
