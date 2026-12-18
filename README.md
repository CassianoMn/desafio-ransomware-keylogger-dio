# Laboratório de Ransomware e Keylogger — Desafio DIO

Projeto prático do desafio da DIO sobre ameaças digitais. O objetivo não é
criar malware operacional, e sim **demonstrar os conceitos em ambiente
isolado**, observar os rastros que essas ameaças deixam e refletir sobre
detecção, mitigação e proteção.

> ⚠️ **Aviso importante**
> Todo o laboratório opera **somente dentro da pasta `sandbox/`**, com dados
> fictícios. O keylogger captura teclas apenas na própria janela (sem hook
> global), não se esconde e não persiste. O envio por e-mail é opt-in e usa
> dry-run por padrão. Nunca execute estas técnicas em sistemas que não sejam
> seus ou para os quais você não tenha autorização por escrito.

---

## Sumário

- [O que foi construído](#o-que-foi-construído)
- [Do exemplo do curso a este laboratório](#do-exemplo-do-curso-a-este-laboratório)
- [Arquitetura do laboratório](#arquitetura-do-laboratório)
- [Configuração do ambiente](#configuração-do-ambiente)
- [Experimento 1 — Ransomware simulado](#experimento-1--ransomware-simulado)
- [Experimento 2 — Keylogger educacional](#experimento-2--keylogger-educacional)
- [Experimento 3 — Envio do log por e-mail](#experimento-3--envio-do-log-por-e-mail)
- [Experimento 4 — Monitor de defesa](#experimento-4--monitor-de-defesa)
- [Reflexão sobre defesa](#reflexão-sobre-defesa)
- [Aprendizados](#aprendizados)
- [Limitações e próximos passos](#limitações-e-próximos-passos)
- [Ética e legalidade](#ética-e-legalidade)
- [Referências](#referências)
- [Como publicar no GitHub](#como-publicar-no-github)

---

## O que foi construído

| Área | Arquivo | O que demonstra |
|---|---|---|
| Ransomware | `ransomware/gerar_arquivos_teste.py` | Cria 7 arquivos fictícios (incluindo subpastas) em `sandbox/vitima/` |
| Ransomware | `ransomware/simulador_ransomware.py` | Cifra com Fernet/AES, renomeia para `.locked`, gera nota de resgate e restaura com verificação SHA-256 |
| Keylogger | `keylogger/keylogger_educacional.py` | Captura teclas apenas na própria janela, grava em `sandbox/keylog.txt` e exige consentimento |
| Exfiltração | `keylogger/enviar_log_email.py` | Simula/envia o log por SMTP; dry-run por padrão e envio real só com `--enviar` |
| Defesa | `defesa/monitor_arquivos.py` | Baseline de integridade, detecção de alterações e indicadores de ransomware |
| Demonstração | `demo.ps1` | Executa o fluxo completo de ransomware + monitor de uma só vez |
| Documentação | `docs/DEFESA.md` | Medidas de prevenção, detecção e resposta para ransomware e keyloggers |
| Diário | `docs/DIARIO.md` | Registro da jornada de aprendizado e decisões do projeto |
| Exemplos | `exemplos/` | Saídas reais geradas durante os testes, sem credenciais |

### O que foi deliberadamente deixado de fora

Este repositório é um **laboratório defensivo**, não um kit de ataque. Por isso
não inclui:

- hook global de teclado (captura de tudo o que é digitado no sistema);
- ocultação de processo, persistência, inicialização automática ou evasão de antivírus;
- propagação em rede, exploração de vulnerabilidades ou movimentação lateral;
- exclusão de cópias de sombra, desativação de recuperação ou destruição de backups;
- cifragem de arquivos fora de `sandbox/`;
- pagamento de resgate, C2 real ou agendamento automático de exfiltração.

Essas decisões são explicadas ao longo do README e em [`docs/DEFESA.md`](docs/DEFESA.md).

---

## Do exemplo do curso a este laboratório

As capturas em `images/curso_ransomware_parte*.png` registram o script de
referência apresentado no curso: ele gera `chave.key`, cifra os arquivos de
`test_files`, sobrescreve o conteúdo original e cria `LEIA ISSO.txt` com uma
mensagem pedindo 1 bitcoin para um endereço fictício.

<details>
<summary>Ver as capturas do código de referência do curso</summary>

| Parte 1 | Parte 2 | Parte 3 |
|---|---|---|
| ![Código do curso — parte 1](images/curso_ransomware_parte1.png) | ![Código do curso — parte 2](images/curso_ransomware_parte2.png) | ![Código do curso — parte 3](images/curso_ransomware_parte3.png) |

</details>

| Exemplo do curso | Este laboratório |
|---|---|
| Cifra arquivos de `test_files/` diretamente | Opera somente em `sandbox/vitima/`, com validação de caminho |
| Chave em `chave.key` na pasta do script | Chave em `sandbox/chave_demo.key`, com permissão restrita e ignorada pelo Git |
| Cifra e sobrescreve o arquivo original | Cifra para `.locked`, guarda metadados e o hash SHA-256 do original |
| Não tem rotina de restauração | `decifrar` restaura e confere o hash de cada arquivo |
| Nota de resgate com pedido de bitcoin | Nota educacional, sem pagamento, com instruções de restauração |
| Sem detecção | Monitor de integridade e indicadores de ransomware |

O keylogger segue a mesma lógica: o conceito de captura de teclas e envio por
e-mail é estudado, mas com escopo de janela, consentimento, dry-run e sem
persistência ou ocultação.

---

## Arquitetura do laboratório

![Arquitetura do laboratório](images/arquitetura.svg)

```mermaid
flowchart LR
    A["sandbox/vitima/<br/>arquivos fictícios"] -->|cifra e renomeia| B["simulador_ransomware.py"]
    B --> C["*.locked + LEIA_ISSO.txt"]
    B --> D["chave_demo.key + metadados"]
    C -->|decifra e valida SHA-256| A
    E["monitor_arquivos.py"] -.->|baseline / verificar / indicadores| A
    F["keylogger_educacional.py<br/>(escopo de janela)"] --> G["sandbox/keylog.txt"]
    G -.->|opt-in / manual| H["enviar_log_email.py"]
```

**Princípios de segurança do lab:**

1. **Isolamento:** os scripts validam caminhos com `Path.resolve()` e recusam
   qualquer operação fora de `sandbox/`.
2. **Dados descartáveis:** nenhum arquivo real, senha ou dado pessoal é usado.
3. **Reversibilidade:** a chave de demonstração fica em `sandbox/chave_demo.key`
   para permitir a restauração — diferente de um ransomware real.
4. **Transparência:** o keylogger tem janela visível, aviso, consentimento e
   escopo limitado. Não há tentativa de esconder sua presença.
5. **Opt-in:** o envio de e-mail só acontece com `--enviar` (ou com a caixa de
   envio marcada na interface) e com credenciais configuradas localmente.

---

## Configuração do ambiente

**Requisitos:** Python 3.10+ (testado com 3.12) e Tkinter (incluído no
instalador padrão do Windows).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se a ativação do ambiente virtual for bloqueada pela política do PowerShell,
use o interpretador diretamente:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe ransomware\simulador_ransomware.py status
```

**Dica para acentos no Windows PowerShell 5.1:**

```powershell
$env:PYTHONUTF8 = "1"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 > $null
```

O script `demo.ps1` já configura isso automaticamente. Se preferir, execute o
laboratório em uma máquina virtual descartável com snapshot.

---

## Experimento 1 — Ransomware simulado

### O que o simulador faz

1. Lista os arquivos de `sandbox/vitima/` (inclusive em subpastas).
2. Gera uma chave Fernet e a salva em `sandbox/chave_demo.key`.
3. Cifra cada arquivo e o renomeia para `<nome>.locked`.
4. Registra em `sandbox/metadados_cifragem.json` o nome original, o nome
   cifrado, o tamanho e o hash SHA-256 do conteúdo original.
5. Cria a nota de resgate `sandbox/vitima/LEIA_ISSO.txt`.
6. Na restauração, decifra, confere o hash SHA-256 e devolve o arquivo ao nome
   original.

Em um ransomware real, a chave não ficaria no computador da vítima, os backups
poderiam ser atingidos e haveria uma operação de extorsão. Aqui, a chave local
existe justamente para tornar o experimento reversível e didático.

### Executando passo a passo

```powershell
# 1. Cria os arquivos fictícios (e limpa execuções anteriores)
python ransomware/gerar_arquivos_teste.py --limpar

# 2. Registra o baseline de integridade
python defesa/monitor_arquivos.py baseline

# 3. Vê o que seria cifrado, sem alterar nada
python ransomware/simulador_ransomware.py cifrar --dry-run

# 4. Cifra os arquivos (simulação)
python ransomware/simulador_ransomware.py cifrar

# 5. Verifica o que mudou e procura indicadores
python defesa/monitor_arquivos.py verificar
python defesa/monitor_arquivos.py indicadores
Get-Content sandbox/vitima/LEIA_ISSO.txt -Encoding UTF8

# 6. Restaura os arquivos
python ransomware/simulador_ransomware.py decifrar

# 7. Confirma que tudo voltou ao estado original
python defesa/monitor_arquivos.py verificar
```

Ou tudo de uma vez:

```powershell
.\demo.ps1
```

### Saída esperada

Trecho de [`exemplos/01_saida_cifragem.txt`](exemplos/01_saida_cifragem.txt):

```text
[início] Cifrando 7 arquivo(s) em sandbox/vitima/
  [cifrado] sandbox/vitima/backup_importante.txt -> sandbox/vitima/backup_importante.txt.locked
  [cifrado] sandbox/vitima/clientes_ficticios.csv -> sandbox/vitima/clientes_ficticios.csv.locked
  ...
[info] Nota de resgate criada em sandbox/vitima/LEIA_ISSO.txt
[ok] 7 arquivo(s) cifrado(s). Metadados em sandbox/metadados_cifragem.json.
```

Após a cifragem, o monitor de integridade mostra a diferença:

```text
[ALTERADO] — nenhum
[AUSENTE]  backup_importante.txt
[AUSENTE]  clientes_ficticios.csv
...
[NOVO]     LEIA_ISSO.txt
[NOVO]     backup_importante.txt.locked
[NOVO]     clientes_ficticios.csv.locked
...
Resumo: 0 alterado(s), 7 ausente(s), 8 novo(s).
```

Arquivos de exemplo gerados nos testes:

- [`exemplos/01_saida_cifragem.txt`](exemplos/01_saida_cifragem.txt)
- [`exemplos/02_saida_verificacao_pos_cifragem.txt`](exemplos/02_saida_verificacao_pos_cifragem.txt)
- [`exemplos/03_saida_indicadores.txt`](exemplos/03_saida_indicadores.txt)
- [`exemplos/04_mensagem_resgate.txt`](exemplos/04_mensagem_resgate.txt)
- [`exemplos/05_saida_decifragem.txt`](exemplos/05_saida_decifragem.txt)
- [`exemplos/06_saida_verificacao_pos_restauracao.txt`](exemplos/06_saida_verificacao_pos_restauracao.txt)

### Comandos do simulador

```text
python ransomware/simulador_ransomware.py cifrar [--dry-run]
python ransomware/simulador_ransomware.py status
python ransomware/simulador_ransomware.py decifrar
```

### Limitações didáticas

- Usa criptografia simétrica (Fernet/AES) com chave local; ransomware reais
  costumam usar criptografia híbrida (AES para arquivos, RSA/Curve25519 para
  proteger a chave) e apagar a chave local.
- Não altera extensão de forma aleatória, não cifra partes de arquivos grandes,
  não apaga cópias de sombra e não se comunica com servidor C2.
- O foco é observar o **impacto nos arquivos**, a **nota de resgate** e os
  **sinais de detecção** (integridade, extensão, nota).

---

## Experimento 2 — Keylogger educacional

### Como funciona

O script abre uma janela Tkinter com uma caixa de texto. As teclas são
capturadas **somente quando a caixa de texto da própria janela recebe o foco**
e somente depois que a caixa de consentimento é marcada.

```powershell
python keylogger/keylogger_educacional.py
```

1. Marque a caixa de consentimento.
2. Clique em **Iniciar captura**.
3. Digite apenas texto fictício, por exemplo: `teste de laboratorio 123`.
4. Clique em **Parar e salvar**.
5. Abra o log:

```powershell
Get-Content sandbox/keylog.txt -Encoding UTF8
```

Formato do log (exemplo em [`exemplos/07_keylog_exemplo.txt`](exemplos/07_keylog_exemplo.txt)):

```text
=== SESSÃO 2026-12-18 17:03:46 ===
# Escopo: somente a janela do keylogger educacional.
[17:03:46.820] O
[17:03:46.820] l
[17:03:46.820] á
[17:03:46.820] [ESPAÇO]
[17:03:46.820] m
...
# Fim da sessão. Total: 28 tecla(s).
```

Opções úteis para demonstração:

```powershell
# Encerra automaticamente após 15 segundos
python keylogger/keylogger_educacional.py --segundos 15

# Já marca a opção de enviar o log por e-mail ao parar (requer .env)
python keylogger/keylogger_educacional.py --auto-enviar
```

### Por que não há hook global?

Um keylogger malicioso típico usa APIs de baixo nível (hooks de teclado,
raw input, filtros de driver ou até dispositivos de hardware) para capturar
**tudo** o que é digitado no sistema, inclusive senhas e dados bancários, e
depois tenta se esconder e persistir.

Neste laboratório, esse comportamento foi intencionalmente evitado:

| Keylogger real | Este laboratório |
|---|---|
| Captura global de todas as teclas | Captura apenas a janela do próprio programa |
| Roda oculto, sem interface | Janela visível com aviso e consentimento |
| Persiste na inicialização | Não instala nada; encerra ao fechar a janela |
| Envia dados silenciosamente | Envio opt-in, com dry-run por padrão |
| Pode capturar senhas reais | Instrui e deve ser usado só com dados fictícios |

Isso permite estudar o conceito (evento de tecla → registro com timestamp →
log em texto → exfiltração) e, ao mesmo tempo, praticar a leitura defensiva
dos indicadores que um keylogger real deixaria.

### O que um keylogger real deixaria como rastro

- processo desconhecido em `Autoruns`, pasta de inicialização, tarefas agendadas
  ou serviços;
- ligação de rede de saída para SMTP, HTTP/HTTPS ou DNS logo após a captura;
- criação repetida de arquivos de log em locais incomuns;
- acesso a APIs de hook de teclado (`SetWindowsHookEx`, `WH_KEYBOARD_LL`) ou
  instalação de driver de filtro;
- consumo de CPU/IO incomum e processos filhos suspeitos.

As medidas de prevenção e detecção estão detalhadas em
[`docs/DEFESA.md`](docs/DEFESA.md).

---

## Experimento 3 — Envio do log por e-mail

O script `keylogger/enviar_log_email.py` demonstra a etapa de exfiltração de
forma controlada. **Por padrão ele apenas simula** (dry-run) e mostra o corpo
da mensagem e uma prévia do log.

### Configuração

```powershell
Copy-Item .env.example .env
notepad .env
```

Preencha com uma conta exclusiva de laboratório. No Gmail, ative a verificação
em duas etapas e gere uma **Senha de app**; não use a senha normal da conta.
O `.env` já está no `.gitignore` e não deve ser versionado.

### Execução

```powershell
# Apenas simula: não conecta ao servidor
python keylogger/enviar_log_email.py --dry-run

# Envia de verdade (use com consciência e somente no seu laboratório)
python keylogger/enviar_log_email.py --enviar
```

Saída resumida do dry-run (arquivo completo em
[`exemplos/08_email_dry_run.txt`](exemplos/08_email_dry_run.txt)):

```text
Configuração SMTP
  Servidor: smtp.example.com:587
  Usuário:  lab***
  Destino:  lab@example.com
  Anexo:    sandbox/keylog_exemplo.txt (666 bytes)

[dry-run] Nenhum e-mail será enviado.
  Assunto: [LAB DIO] Log do keylogger educacional
  --- corpo da mensagem ---
  | Olá,
  | Este e-mail foi gerado pelo laboratório educacional do Desafio DIO.
  ...
```

Proteções implementadas:

- o anexo precisa estar dentro de `sandbox/`;
- a senha nunca é impressa;
- o envio real exige `--enviar` (ou opt-in na interface);
- o script não agenda execução, não persiste e não tenta burlar controles.

### O que um malware real faria diferente

Em vez de SMTP manual, o código malicioso costuma:

- agendar ou disparar o envio em intervalos;
- usar HTTPS, DNS tunneling ou serviços legítimos de nuvem;
- criptografar/compactar o log antes de enviar;
- esconder o processo e apagar rastros;
- vender os dados em fóruns ou usá-los para acessar contas.

É justamente por isso que **monitoramento de saída** (firewall, proxy, DNS,
EDR) é tão importante: o dado precisa sair da rede para ter valor.

---

## Experimento 4 — Monitor de defesa

O script `defesa/monitor_arquivos.py` é uma versão didática de um FIM
(*File Integrity Monitoring*).

```powershell
# Registra hashes SHA-256 dos arquivos atuais
python defesa/monitor_arquivos.py baseline

# Compara o estado atual com o baseline
python defesa/monitor_arquivos.py verificar

# Procura extensões suspeitas, notas de resgate e artefatos de cifragem
python defesa/monitor_arquivos.py indicadores
```

Os comandos `verificar` e `indicadores` aceitam `--falhar`, que retorna código
de saída 1 quando encontra algo — útil para integrar com automações ou CI.

Exemplo de indicadores durante a cifragem:

```text
[!] 7 arquivo(s) com extensão suspeita .locked
[!] nota de resgate encontrada: sandbox/vitima/LEIA_ISSO.txt
[!] chave de demonstração presente: sandbox/chave_demo.key (esperado no lab; anômalo em produção)
[!] metadados de cifragem presentes: sandbox/metadados_cifragem.json (esperado no lab; anômalo em produção)
```

Depois da restauração, `verificar` volta a mostrar “Nenhuma alteração
detectada.” Isso mostra, na prática, o valor de uma **linha de base confiável**
e de **backups íntegros**.

---

## Reflexão sobre defesa

A parte mais importante do desafio não é o código que cifra ou captura teclas,
e sim entender como **detectar, mitigar e se proteger**. Um resumo:

| Ameaça | Prevenção | Detecção | Resposta |
|---|---|---|---|
| Ransomware | Backups 3-2-1 (offline/imutáveis) testados, patches, MFA, menor privilégio, segmentação, EDR, filtragem de e-mail/web | Alterações em massa com `.locked`, notas de resgate, queda de integridade, acesso a cópias de sombra, processos anômalos | Isolar o host, preservar evidências, restaurar backups, investigar a entrada, notificar os envolvidos |
| Keylogger | EDR/antivírus atualizado, allowlisting, patches, gerenciador de senhas, MFA, não instalar software pirata, cuidado com macros e anexos | Processos desconhecidos, hooks de teclado, conexões de saída incomuns, arquivos de log recorrentes, entradas de inicialização | Remover o host da rede, investigar, trocar senhas em dispositivo limpo, revisar acessos, restaurar o sistema se necessário |
| Exfiltração | Firewall de saída, proxy, segmentação, DLP, princípio do menor privilégio | Picos de tráfego para SMTP/HTTPS/DNS, envios para destinos incomuns, uso de serviços de nuvem não aprovados | Bloquear destino, revogar tokens, notificar, analisar escopo dos dados vazados |

### Camadas de defesa em profundidade

1. **Pessoas:** conscientização sobre phishing, anexos, macros, senhas e
   importância de reportar incidentes.
2. **Processos:** política de backups, plano de resposta a incidentes, revisão
   de acessos, gestão de mudanças, teste de restauração.
3. **Tecnologia:** antivírus/EDR, firewall, segmentação, MFA, patches,
   criptografia de disco, menor privilégio, monitoramento e logging.
4. **Ambiente:** sandbox/VM com snapshot para testes, rede isolada, contas
   descartáveis, nenhum dado real no laboratório.

### As cinco medidas de maior impacto

1. **Backups offline/imutáveis e testados** — sem eles, não há recuperação
   confiável de ransomware.
2. **Atualizações e patches** — muitas invasões começam por sistemas sem
   correção ou softwares piratas.
3. **MFA em contas importantes** — dificulta acesso mesmo quando uma senha
   vaza.
4. **Menor privilégio** — o usuário comum não deve ser administrador local,
   e contas de serviço não devem ter acesso amplo.
5. **Conscientização** — a maioria dos incidentes começa com uma decisão
   humana (clicar, abrir anexo, instalar programa, reutilizar senha).

A análise completa está em [`docs/DEFESA.md`](docs/DEFESA.md).

---

## Aprendizados

- **Criptografia é a parte fácil.** O desafio real do ransomware é gestão de
  chaves, distribuição, extorsão e resiliência das vítimas. O laboratório
  escancara isso ao deixar a chave local: sem backup, nem a vítima nem o
  resgate garantem recuperação.
- **Ransomware é um processo, não só um executável.** Há acesso inicial,
  reconhecimento, roubo de dados, cifragem, nota de resgate e extorsão. Parar
  uma etapa reduz o impacto.
- **Keyloggers são simples de escrever, mas deixam rastros.** O difícil para o
  atacante é capturar sem ser notado; o difícil para a defesa é ter telemetria
  e processos para agir.
- **Detecção depende de uma referência.** Sem baseline, é difícil saber o que
  mudou. O mesmo vale para inventário de ativos, logs e linha de base de rede.
- **Defesa em profundidade não é slogan.** Nenhum controle sozinho resolve:
  antivírus falha, usuário clica, backup fica online por descuido. Camadas
  diferentes cobrem falhas diferentes.
- **Documentar e limitar o escopo é parte da segurança.** Um laboratório bem
  isolado, com avisos e opt-in, ensina sem virar ferramenta de abuso.
- **Ética faz parte da competência técnica.** Saber como um ataque funciona
  serve para defender melhor, não para prejudicar terceiros.

O relato completo da jornada está em [`docs/DIARIO.md`](docs/DIARIO.md).

---

## Limitações e próximos passos

**Limitações atuais:**

- criptografia simétrica simples, sem criptografia híbrida;
- sem persistência, escalonamento, movimentação lateral ou evasão;
- keylogger sem hook global e sem coleta de área de transferência;
- envio de e-mail manual/opt-in, sem agendamento nem C2;
- monitor de integridade restrito a `sandbox/vitima/`;
- sem testes automatizados formais (o `demo.ps1` funciona como teste de fumaça).

**Ideias para evoluir:**

- adicionar testes unitários com `pytest` para o cifrador e o monitor;
- gerar relatório HTML da verificação de integridade;
- comparar entropia dos arquivos antes e depois da cifragem;
- incluir regras de exemplo para Sysmon/Suricata/YARA em `docs/`;
- escrever um playbook de resposta a incidentes específico para o laboratório;
- gravar um vídeo curto ou adicionar screenshots em `images/`.

---

## Ética e legalidade

Este projeto tem finalidade exclusivamente educacional. No Brasil, o acesso
não autorizado a sistemas e a interferência em dispositivos são tipificados na
**Lei nº 12.737/2012** (alterou o Código Penal) e o tratamento de dados pessoais
é regulado pela **LGPD (Lei nº 13.709/2018)**. Em outros países, aplicam-se
normas equivalentes.

- Use somente em máquina própria, VM descartável ou ambiente com autorização
  formal.
- Não colete dados reais de terceiros.
- Não envie logs para contas que não sejam suas.
- Se encontrar uma vulnerabilidade real, siga uma política de divulgação
  responsável.

---

## Referências

- DIO — plataforma do desafio: <https://www.dio.me/>
- No More Ransom Project: <https://www.nomoreransom.org/>
- CISA — StopRansomware: <https://www.cisa.gov/stopransomware>
- CISA — #StopRansomware Guide: <https://www.cisa.gov/resources-tools/resources/stopransomware-guide>
- MITRE ATT&CK — T1486 (Data Encrypted for Impact): <https://attack.mitre.org/techniques/T1486/>
- MITRE ATT&CK — T1056.001 (Input Capture: Keylogging): <https://attack.mitre.org/techniques/T1056/001/>
- MITRE ATT&CK — T1041 (Exfiltration Over C2 Channel): <https://attack.mitre.org/techniques/T1041/>
- Microsoft — Proteção contra ransomware / Acesso controlado a pastas: <https://learn.microsoft.com/defender-endpoint/ransomware-protection>
- NIST — Cybersecurity Framework 2.0: <https://www.nist.gov/cyberframework>
- Documentação do `cryptography` (Fernet): <https://cryptography.io/en/latest/fernet/>
- Sysinternals — Autoruns e Process Explorer: <https://learn.microsoft.com/sysinternals/>
- Lei nº 12.737/2012: <https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2012/lei/l12737.htm>
- LGPD — Lei nº 13.709/2018: <https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm>

---

## Como publicar no GitHub

O passo a passo completo está em [`docs/COMO_PUBLICAR.md`](docs/COMO_PUBLICAR.md).
Resumo:

```powershell
git init
git add .
git commit -m "feat: laboratorio educacional de ransomware e keylogger"
git branch -M main
gh repo create desafio-ransomware-keylogger-dio --public --source=. --remote=origin --push
```

Antes de publicar, confirme que `.env` e arquivos gerados em `sandbox/` não
foram incluídos no commit (`git status`).

---

## Licença

Distribuído sob a licença MIT. Veja [`LICENSE`](LICENSE).
