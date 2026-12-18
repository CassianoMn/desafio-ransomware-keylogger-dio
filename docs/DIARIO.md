# Diário de bordo — Desafio DIO Ransomware e Keylogger

**Data do registro:** 18/12/2026
**Objetivo:** transformar os conceitos do curso em um laboratório Python
executável, seguro e documentado, com foco em entender o ataque para construir
melhores defesas.

---

## 1. Ponto de partida

O desafio pedia dois exemplos clássicos:

- **Ransomware simulado:** criar arquivos de teste, cifrar, descriptografar e
  gerar uma mensagem de resgate.
- **Keylogger simulado:** capturar teclas em arquivo `.txt`, torná-lo mais
  furtivo e implementar envio automático por e-mail.
- **Reflexão sobre defesa:** documentar prevenção, antivírus, firewall,
  sandboxing e conscientização.

Logo percebi um conflito importante: “tornar furtivo” e “enviar automaticamente”
são exatamente as características que transformam um exercício em uma
ferramenta potencialmente perigosa. A proposta deste projeto foi manter o
**valor didático** e reduzir o **risco de uso indevido**.

---

## 2. Decisões de segurança do projeto

| Tema | Decisão | Motivo |
|---|---|---|
| Ransomware | Opera só em `sandbox/vitima/` | Evita dano acidental a arquivos reais |
| Ransomware | Chave salva em `sandbox/chave_demo.key` | Permite demonstrar restauração; em ataque real a chave não estaria lá |
| Ransomware | Sem persistência, evasão, propagação ou exclusão de backups | O foco é o impacto nos arquivos e a detecção |
| Ransomware | Metadados e hash SHA-256 | Permite verificar integridade na restauração e discutir backups |
| Keylogger | Captura somente a própria janela Tkinter | Não intercepta senhas e dados de todo o sistema |
| Keylogger | Janela visível, aviso e consentimento | Demonstra transparência e diferença em relação a malware |
| Keylogger | Sem hook global, sem persistência, sem ocultação | Reduz risco e mantém o foco defensivo |
| E-mail | Dry-run por padrão e envio só com `--enviar` | Evita exfiltração acidental |
| E-mail | Anexo restrito a `sandbox/` e senha nunca impressa | Higiene de segurança |
| Segredos | `.env` no `.gitignore`; saídas de `sandbox/` não versionadas | Evita vazamento de credenciais e lixo no repositório |
| Defesa | Monitor de integridade e indicadores | Mostra que o laboratório também ensina a detectar |

Essas escolhas também são uma boa prática de engenharia: um projeto de
segurança precisa ser seguro por padrão.

---

## 3. O que foi construído

### 3.1 Ransomware simulado

Arquivos:

- `ransomware/gerar_arquivos_teste.py`
- `ransomware/simulador_ransomware.py`

Fluxo:

1. O gerador cria 7 arquivos fictícios, inclusive em subpastas.
2. O simulador lista os arquivos, cifra com Fernet (AES) e renomeia para
   `.locked`.
3. Um JSON de metadados guarda nome original, nome cifrado, tamanho e SHA-256.
4. Uma nota `LEIA_ISSO.txt` é criada com explicações e instruções.
5. O comando `decifrar` restaura os arquivos, valida os hashes e remove a nota
   e os metadados.

Detalhes de segurança implementados:

- validação de caminho com `.resolve()` para impedir acesso fora de `sandbox/`;
- proteção contra *path traversal* nos metadados;
- escrita atômica com arquivo temporário + `os.replace`;
- escrita incremental dos metadados, permitindo restauração parcial;
- recusa de nova cifragem enquanto houver metadados pendentes;
- não segue links simbólicos;
- mensagens de erro amigáveis e código de saída adequado.

### 3.2 Keylogger educacional

Arquivo: `keylogger/keylogger_educacional.py`

- Interface Tkinter com aviso, consentimento, caixa de texto e botões.
- Captura apenas eventos de tecla recebidos pela própria caixa de texto.
- Converte teclas especiais em rótulos legíveis (`[ESPAÇO]`, `[ENTER]` etc.).
- Grava em `sandbox/keylog.txt` com timestamp e flush imediato.
- Permite auto-encerramento com `--segundos` e opt-in de envio com
  `--auto-enviar`.

O que eu deliberadamente **não** fiz:

- não usei `pynput` nem hook global;
- não escondi processo, janela ou arquivo;
- não criei persistência em inicialização, serviços ou tarefas agendadas;
- não capturei clipboard, tela ou senhas de outras janelas.

Mesmo assim, o conceito central ficou claro: um evento de tecla pode ser
transformado em registro e o registro pode ser exfiltrado. A diferença entre
este lab e malware real está no escopo, na transparência e no consentimento.

### 3.3 Envio por e-mail

Arquivo: `keylogger/enviar_log_email.py`

- Usa apenas bibliotecas padrão (`smtplib`, `ssl`, `email`).
- Carrega configuração de `.env` ou variáveis de ambiente.
- Valida que o anexo está dentro de `sandbox/`.
- Mostra o corpo e uma prévia do log no modo dry-run.
- Só envia com `--enviar`.
- Suporta SSL direto (porta 465) e STARTTLS (porta 587).
- Nunca imprime a senha.

### 3.4 Monitor de defesa

Arquivo: `defesa/monitor_arquivos.py`

- `baseline`: calcula SHA-256 dos arquivos.
- `verificar`: compara o estado atual e lista alterados, ausentes e novos.
- `indicadores`: procura `.locked`, notas de resgate, chave de demonstração e
  metadados de cifragem.

É uma versão didática de FIM (*File Integrity Monitoring*) e de regras de
detecção que ajudam a perceber ransomware cedo.

---

## 4. Resultados dos testes

| Teste | Resultado |
|---|---|
| Compilação dos scripts (`py_compile`) | OK |
| Geração dos arquivos fictícios | 7 arquivos criados |
| Baseline de integridade | 7 arquivos registrados |
| Cifragem | 7 arquivos cifrados, 7 `.locked`, 1 nota criada |
| Verificação pós-cifragem | 0 alterados, 7 ausentes, 8 novos |
| Indicadores | 7 `.locked`, nota de resgate, chave e metadados detectados |
| Restauração | 7 arquivos restaurados, hashes conferidos |
| Verificação pós-restauração | Nenhuma alteração detectada |
| `demo.ps1` (fluxo completo) | Concluído sem erros |
| `Registrador` do keylogger | 4 teclas de teste gravadas corretamente |
| Construção da janela Tkinter | OK (janela criada e destruída em teste) |
| Dry-run de e-mail | OK, usando variáveis fictícias |
| E-mail sem configuração | Erro amigável listando variáveis ausentes |
| Anexo fora de `sandbox/` | Bloqueado com mensagem clara |

As saídas reais dos testes foram salvas em [`exemplos/`](../exemplos/).

---

## 5. Dificuldades e aprendizados técnicos

### 5.1 Acentos no Windows PowerShell 5.1

Os primeiros testes mostraram acentos quebrados no terminal. Causa: diferença
entre a codificação do Python e a página de código do console. Solução:

- `$env:PYTHONUTF8 = "1"` e `[Console]::OutputEncoding = UTF8` no `demo.ps1`;
- `Get-Content ... -Encoding UTF8` ao ler a nota de resgate;
- título das seções do PowerShell em ASCII para não depender do BOM do script.

Aprendizado: codificação de caracteres é parte da confiabilidade de qualquer
ferramenta de linha de comando.

### 5.2 Criptografia versus gestão de chaves

Cifrar com Fernet foi a parte mais simples. O desafio real é a chave: quem a
possui, onde ela fica, como protegê-la e o que acontece se for perdida. O
laboratório deixa isso explícito ao manter a chave local e recusar a
restauração quando ela não existe.

### 5.3 Detecção é mais fácil com linha de base

Sem o baseline de hashes, o monitor não saberia o que mudou. Isso vale para
muito mais do que arquivos: inventário de ativos, linhas de base de rede,
comportamento de usuários e configuração de servidores também precisam de uma
referência confiável.

### 5.4 Um keylogger “de brinquedo” já ensina muito

Mesmo sem hook global, o exercício mostrou:

- como eventos de tecla viram registros;
- por que logs em texto são fáceis de exfiltrar;
- por que o tráfego de saída precisa ser monitorado;
- por que privilégio mínimo e allowlisting importam.

### 5.5 Segurança do próprio laboratório

Pensar em como impedir que o experimento saia do sandbox foi tão importante
quanto escrever o experimento. Validação de caminhos, hash, escrita atômica,
dry-run, opt-in e `.gitignore` são exemplos de controles que também existem em
sistemas reais.

---

## 6. Reflexão sobre defesa

O laboratório deixou claro que:

1. **Backup é o controle mais crítico contra ransomware.** E precisa ser
   offline/imutável e testado; um backup no mesmo computador não serve.
2. **Cifrar é fácil; recuperar é difícil.** A vítima depende de cópias
   íntegras, não da boa vontade do atacante.
3. **Keylogger é simples de fazer, mas deixa sinais.** O desafio da defesa é
   ter telemetria e um processo para investigar.
4. **Antivírus não é suficiente.** É preciso combinar EDR, firewall de saída,
   patches, MFA, menor privilégio e conscientização.
5. **Exfiltração é o ponto invisível.** O dado só importa para o atacante se
   sair da rede; monitorar saída é essencial.
6. **Ética e escopo são parte da competência técnica.** O mesmo conhecimento
   que simula um ataque ajuda a defender, e a diferença está na autorização e
   no objetivo.

---

## 7. Próximos passos

- [ ] Adicionar screenshots em `images/` seguindo `images/README.md`.
- [ ] Escrever testes com `pytest` para o cifrador e o monitor.
- [ ] Criar regras de exemplo para Sysmon/Sigma/YARA em `docs/`.
- [ ] Comparar entropia dos arquivos antes e depois da cifragem.
- [ ] Simular restauração positiva e negativa (chave errada, backup ausente).
- [ ] Gravar um vídeo curto demonstrando o fluxo completo.
- [ ] Publicar o repositório e adicionar tags/tópicos no GitHub.

---

## 8. Perguntas para revisão

- Qual a diferença entre o laboratório e um ransomware real? O que isso ensina
  sobre backup?
- Por que guardar a chave localmente muda completamente a análise?
- Que sinais o monitor de integridade detectou? Como isso seria visto em escala?
- Por que o keylogger deste projeto não tem hook global? Como um hook global
  funcionaria e como seria detectado?
- Por que o envio de e-mail é opt-in e dry-run por padrão? Como um atacante
  real faria diferente?
- Quais controles você recomendaria para uma pequena empresa hoje, com pouco
  orçamento?
