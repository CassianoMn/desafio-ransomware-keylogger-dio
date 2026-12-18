# Defesa contra ransomware e keyloggers

Documento de apoio ao laboratório do Desafio DIO. A ideia é sair do
“funcionou no meu teste” e responder: **como isso é detectado, mitigado e
respondido no mundo real?**

> Este material é educativo. Os comandos e procedimentos de resposta devem ser
> validados no contexto da sua organização e, se necessário, executados por
> profissionais de segurança.

---

## 1. Premissas

- **Nenhum controle isolado é suficiente.** Antivírus falha, usuário erra,
  backup fica online por descuido. A defesa precisa de camadas.
- **Prevenção, detecção e resposta são igualmente importantes.** Um controle
  que bloqueia ataques comuns não substitui a capacidade de perceber e conter
  um incidente.
- **Segurança depende de contexto.** Uma máquina doméstica, uma pequena
  empresa e um datacenter têm riscos e orçamentos diferentes.
- **Dados e acessos são o ativo a proteger.** Criptografia e captura de teclas
  são meios; o objetivo do atacante é acesso, dados ou dinheiro.

---

## 2. Ransomware

### 2.1 Como a ameaça opera

Ransomware moderno costuma ser operado como serviço (RaaS) e combina várias
etapas:

1. **Acesso inicial:** e-mail de phishing com anexo/link, exploração de
   serviço exposto (RDP, VPN, servidor web), credenciais vazadas/reutilizadas,
   software pirata ou comprometimento de fornecedor.
2. **Execução e persistência:** script, executável, macro, tarefa agendada,
   serviço ou chave de inicialização.
3. **Escalonamento de privilégios e movimento lateral:** abuso de contas de
   administrador, credenciais salvas em memória/navegador, compartilhamentos
   SMB, ferramentas de administração remota.
4. **Reconhecimento:** mapeamento de discos, servidores, backups e contas.
5. **Evasão de defesas:** desativação de antivírus/EDR, exclusão de cópias de
   sombra, limpeza de logs, uso de binários legítimos do sistema (*living off
   the land*).
6. **Exfiltração (cada vez mais comum):** roubo de dados antes da cifragem
   para dupla extorsão (“pague para receber a chave e para não vazar dados”).
7. **Impacto:** cifragem em massa, renomeação de arquivos, notas de resgate e
   destruição de cópias de segurança acessíveis.

Técnica MITRE ATT&CK relacionada: **T1486 — Data Encrypted for Impact**.

### 2.2 Indicadores de comprometimento e de impacto

| Indicador | Onde observar | Por que importa |
|---|---|---|
| Muitos arquivos renomeados em pouco tempo (`.locked`, `.enc`, extensões aleatórias) | EDR, Sysmon, monitor de integridade, file server | Sinal clássico de cifragem em massa |
| Criação de notas de resgate (`LEIA_ISSO.txt`, `DECRYPT_INSTRUCTIONS.txt`, etc.) | File server, endpoints, EDR | Confirma o impacto e ajuda a identificar a família |
| Aumento súbito de entropia ou alteração de cabeçalhos | Ferramentas de FIM, análise forense | Arquivos cifrados têm conteúdo de alta entropia |
| Exclusão de cópias de sombra ou desativação da recuperação do sistema | Logs de processo (Sysmon 1, Security 4688), logs de serviço | Ransomware tenta impedir restauração local |
| Processos incomuns executando `vssadmin`, `wbadmin`, `bcdedit`, `wmic` ou `powershell` com argumentos destrutivos | EDR, Sysmon, SIEM | Comandos típicos de sabotagem de backup |
| Serviços ou antivírus parados sem mudança autorizada | Logs de serviço (System 7045), EDR | Tentativa de evasão |
| Criação de contas ou adição a grupos administrativos | Security 4720, 4728, 4732 | Persistência e escalonamento |
| Acesso a muitos compartilhamentos em pouco tempo | Logs de file server (4663), EDR | Movimento lateral antes da cifragem |
| Picos de envio para destinos desconhecidos ou serviços de nuvem | Firewall, proxy, DNS, NetFlow | Possível exfiltração |
| Queda de integridade em backups ou falha de jobs | Monitoramento de backup | Pode indicar ataque à cadeia de backup |
| Arquivos “isca” alterados | Monitor de integridade / canary files | Alerta precoce, com baixo falso positivo |

Os eventos do Windows citados são exemplos. Os IDs e a disponibilidade variam
conforme a versão, a auditoria habilitada e a coleta via Sysmon/EDR.

### 2.3 Prevenção

**Backups (controle mais importante)**

- Siga a regra **3-2-1**: pelo menos 3 cópias, em 2 mídias diferentes, com 1
  fora do local.
- Adicione **1 cópia offline ou imutável** (fita, disco desconectado, armazenamento
  com *object lock* / WORM) e **0 erros de restauração** — teste regularmente.
- Mantenha as credenciais do backup separadas das credenciais do domínio.
- Restrinja quem pode apagar backups, habilite MFA no console de backup e
  monitore alterações de retenção.
- Criptografe os backups e guarde as chaves separadamente.

**Gestão de identidades e acessos**

- MFA em e-mail, VPN, RDP, administração e serviços críticos.
- Gerenciador de senhas para pessoas e cofres para segredos de serviço.
- Menor privilégio: usuário comum não é administrador local; contas de
  serviço não têm acesso amplo; acesso administrativo é separado e temporário.
- Desative contas inativas e revogue sessões/tokens em caso de suspeita.
- Restrinja RDP e SMB à rede interna/VPN com MFA; nunca exponha RDP diretamente
  à internet.

**Atualizações e configuração**

- Patch management para sistema operacional, navegador, Office, VPN, servidores
  e aplicações expostas.
- Remova ou desative serviços desnecessários; feche portas de administração.
- Segmentação de rede: estações não devem conversar livremente com servidores
  de backup nem com toda a rede.
- Bloqueio de macros do Office por política, quando possível; *application
  control* / allowlisting em servidores críticos.

**E-mail, web e usuários**

- SPF, DKIM e DMARC configurados; filtragem de anexos e sandbox de links.
- Bloqueio de tipos de arquivo executáveis e scripts vindos de e-mail.
- Treinamento frequente e botão de “reportar phishing”.
- Cultura de reportar erros sem punição: agilidade na detecção vale mais do que
  esconder o clique.

**Endpoint**

- Antivírus/EDR atualizado com proteção comportamental.
- No Microsoft Defender, avaliar **Controlled Folder Access** (Acesso controlado
  a pastas) e regras de redução de superfície de ataque (ASR).
- Ativar logs de PowerShell e Sysmon; centralizar eventos.
- Considerar arquivos-isca em compartilhamentos para detectar cifragem em massa.
- Nunca instalar software pirata ou “ativadores”; são vetores comuns.

### 2.4 Detecção

- **File Integrity Monitoring (FIM):** baseline de hashes e alerta para
  alterações em massa, como o `monitor_arquivos.py` deste laboratório.
- **EDR/SIEM:** correlação de processos, arquivos e rede. Exemplos de fontes:
  Sysmon (1 criação de processo, 3 conexão de rede, 8 CreateRemoteThread,
  10 ProcessAccess, 11 FileCreate, 22 DNS, 23 FileDelete, 26 FileDeleteDetected),
  Security (4688, 4663, 4720, 4728, 4624/4625) e System (7045).
- **Canary files / honeytokens:** arquivos com nomes atrativos e monitorados;
  qualquer alteração gera alerta precoce.
- **Backup:** alerta para falha de job, exclusão de snapshot, alteração de
  retenção ou queda abrupta de volume.
- **Rede:** aumento de tráfego de saída, conexões para destinos incomuns,
  consultas DNS em massa, uso de serviços de nuvem não aprovados.
- **Regras de detecção:** Sigma, YARA e regras do EDR para comandos de
  sabotagem de backup, criação de notas de resgate e renomeações em massa.
  Teste as regras em ambiente controlado para evitar falsos positivos.

### 2.5 Resposta a incidente

Siga um processo estruturado (por exemplo, NIST SP 800-61):

1. **Preparação:** plano escrito, contatos, backups testados, acesso a
   ferramentas forenses, papéis definidos.
2. **Identificação:** confirmar o incidente, escopo, sistemas afetados, dados
   envolvidos e possível exfiltração.
3. **Contenção:** isolar os hosts da rede (sem desligar de imediato se houver
   necessidade de preservar memória), bloquear destinos/IOCs no firewall e
   proxy, desativar contas comprometidas, revogar tokens.
4. **Erradicação:** identificar a porta de entrada, remover persistência,
   corrigir a vulnerabilidade, aplicar patches e senhas novas a partir de
   dispositivo limpo.
5. **Recuperação:** restaurar de backup íntegro e testado, monitorar de perto,
   validar integridade antes de reconectar à rede.
6. **Lições aprendidas:** registrar cronologia, causa raiz, o que funcionou,
   o que falhou e quais controles serão melhorados.

**Sobre pagar o resgate:** não há garantia de recuperação, o pagamento financia
a atividade criminosa e pode envolver sanções. A recomendação geral é não
pagar; priorize contenção, backup e apoio especializado. No Brasil, considere
acionar o CERT.br e avaliar obrigações da LGPD/ANPD se houver dados pessoais
envolvidos.

### 2.6 O que o laboratório ensina sobre backup

No simulador, a chave está em `sandbox/chave_demo.key` e o processo é
reversível. Em um ataque real, a chave não estaria disponível. A única
recuperação confiável seria uma cópia **fora do alcance do atacante**. Por isso
o arquivo `backup_importante.txt` do laboratório é cifrado junto com os demais:
um “backup” no mesmo disco e com as mesmas permissões não é backup de verdade.

---

## 3. Keyloggers

### 3.1 Tipos e formas de instalação

| Tipo | Como funciona | Exemplo de risco |
|---|---|---|
| Hook de teclado em espaço de usuário | Registra eventos de teclado via API do sistema | Malware simples, scripts maliciosos |
| Hook em nível de kernel / driver | Intercepta entrada antes de chegar às aplicações | Rootkits, malware com privilégio |
| Raw input / polling | Lê dispositivos de entrada diretamente | Software suspeito com acesso a HID |
| Form grabbing / browser | Captura dados enviados em formulários ou extensões | Extensões maliciosas, infostealers |
| Keylogger de hardware | Dispositivo físico entre teclado e computador | Espionagem física, acesso a USB |
| Câmera/gravação de tela e clipboard | Complementa a captura de teclas | Infostealers modernos |

Vetores comuns: phishing, software pirata, instaladores falsos, macros,
extensões de navegador, dependências comprometidas e acesso físico.

### 3.2 Indicadores

- Processo desconhecido em execução ou em inicialização automática.
- Entrada em `Run`/`RunOnce`, pasta Startup, tarefas agendadas, serviços ou
  drivers sem assinatura confiável.
- Chamadas a APIs de hook de teclado (`SetWindowsHookEx` com `WH_KEYBOARD_LL`,
  por exemplo) ou instalação de filtro de teclado.
- Arquivos de log crescendo em locais incomuns (`%APPDATA%`, `%TEMP%`,
  `ProgramData`).
- Conexões de saída para SMTP (587/465), HTTP/HTTPS ou DNS em horários
  estranhos, especialmente logo após digitação.
- Consumo de CPU/IO anormal, processos filhos suspeitos ou técnicas de
  injeção (Sysmon 8/10 em contexto incomum).
- Extensões de navegador com permissões excessivas.
- Acesso físico não autorizado ou adaptadores desconhecidos no teclado.

### 3.3 Prevenção

- EDR/antivírus atualizado e allowlisting de aplicações em ambientes críticos.
- Baixar software somente de fontes oficiais; proibir “ativadores” e versões
  pirateadas.
- Navegador e extensões atualizados; remover extensões que você não usa e
  revisar permissões.
- Gerenciador de senhas + MFA, preferencialmente chaves de segurança
  (FIDO2/passkeys) e não apenas códigos por SMS.
- Evitar digitar senhas em computadores públicos ou de terceiros.
- Bloquear macros e scripts não confiáveis; treinar usuários para reportar
  e-mails e pop-ups suspeitos.
- Firewall de saída e proxy com política de destinos permitidos.
- Não confiar apenas no teclado virtual: malware com acesso à tela ou à área
  de transferência pode contornar essa proteção.
- Em caso de comprometimento, reinstalar o sistema a partir de mídia limpa é
  mais seguro do que tentar “limpar” manualmente.

### 3.4 Detecção

- **Endpoint:** EDR com telemetria de processos, hooks, injeção e rede.
- **Windows:** revisar `Autoruns`, `Process Explorer` e `Process Monitor`;
  consultar tarefas agendadas, serviços, drivers e entradas de inicialização.
  Exemplos de consulta somente leitura em PowerShell:
  - `Get-CimInstance Win32_StartupCommand`
  - `Get-ScheduledTask`
  - `Get-Service`
  - `driverquery /v`
- **Sysmon/SIEM:** eventos 1 (processo), 8 (CreateRemoteThread), 10
  (ProcessAccess), 11 (FileCreate), 22 (DNS) e 3 (NetworkConnect) ajudam a
  correlacionar criação de log, acesso a teclado e saída de rede.
- **Rede:** alertas para SMTP de estações que não deveriam enviar e-mail,
  destinos desconhecidos e consultas DNS periódicas.
- **Assinaturas e regras:** YARA/Sigma para famílias conhecidas, com cuidado
  para não gerar falsos positivos em ferramentas de acessibilidade.

### 3.5 Se houver suspeita de captura de senha

Trate as credenciais digitadas como comprometidas:

1. Em um dispositivo limpo, troque a senha e revogue sessões/tokens.
2. Ative ou renove o MFA; se possível, prefira chave física/passkey.
3. Verifique acessos recentes, regras de encaminhamento de e-mail e métodos de
   recuperação alterados.
4. Avise os contatos e serviços afetados (banco, e-mail, redes sociais).
5. Reinstale o sistema comprometido antes de usá-lo novamente.
6. Se dados pessoais de terceiros foram expostos, avalie obrigações legais
   (LGPD) e comunique os titulares conforme o caso.

---

## 4. Defesa em profundidade

| Camada | Ransomware | Keylogger | Exfiltração |
|---|---|---|---|
| Pessoas | Reconhecer phishing, não abrir macros, reportar incidentes | Não instalar software pirata, revisar extensões, usar gerenciador de senhas | Saber o que pode ser enviado para fora e por quais canais |
| Processos | Backups testados, plano de resposta, revisão de acessos | Gestão de software aprovado, resposta a incidentes, revogação de credenciais | Classificação de dados, DLP, aprovação de serviços de nuvem |
| Tecnologia | EDR/AV, patches, segmentação, MFA, FIM, canary files | EDR, allowlisting, firewall de saída, logs de processo, MFA | Firewall de saída, proxy, DNS, SIEM, NetFlow, DLP |
| Monitoramento | Alertas de integridade, backup e processos | Alertas de processo, hook e rede | Detecção de anomalia de volume/destino e horário |
| Recuperação | Restaurar backup offline e validar | Reinstalar sistema limpo e trocar credenciais | Revogar tokens, notificar, analisar escopo |

### Sandboxing e ambiente de teste

- Prefira **máquina virtual com snapshot** e rede isolada (NAT/host-only sem
  acesso à rede da empresa).
- Use conta de usuário descartável, sem credenciais reais e sem pasta
  compartilhada com o host.
- Desative clipboard compartilhado e pastas compartilhadas durante os testes.
- Ao terminar, reverta o snapshot; não reaproveite o ambiente para atividades
  pessoais.
- Trate qualquer artefato gerado como potencialmente sensível e não o publique
  sem revisão.

### Antivírus, firewall e EDR não são suficientes sozinhos

- Antivírus tradicional depende de assinaturas e pode não reconhecer variantes
  novas. EDR acrescenta comportamento e correlação, mas também precisa de
  configuração e monitoramento.
- Firewall de saída ajuda a conter exfiltração, mas não impede um processo
  legítimo comprometido de usar destinos permitidos.
- Sandboxing reduz o impacto de um erro, mas não substitui patches, backups e
  conscientização.
- Conscientização sem controles técnicos gera frustração; controles técnicos
  sem pessoas treinadas geram incidentes não reportados.

---

## 5. Checklist prático

### Para usuário doméstico

- [ ] Backups automáticos em nuvem + cópia offline ocasional (HD externo
      desconectado após o backup).
- [ ] Testar a restauração de pelo menos alguns arquivos.
- [ ] Atualizações automáticas do sistema e do navegador.
- [ ] MFA em e-mail, banco e redes sociais; gerenciador de senhas.
- [ ] Antivírus/Defender ativo e firewall habilitado.
- [ ] Não instalar programas piratas; baixar de lojas e sites oficiais.
- [ ] Cuidado com anexos, macros e links de mensagens inesperadas.
- [ ] Revisar extensões do navegador e permissões de aplicativos.

### Para pequena empresa

- [ ] Backup 3-2-1 com cópia offline/imutável e teste de restauração documentado.
- [ ] Inventário de ativos e responsáveis.
- [ ] MFA e menor privilégio; contas administrativas separadas.
- [ ] RDP/VPN/SMB restritos, com MFA e sem exposição direta à internet.
- [ ] EDR/antivírus gerenciado, patches e política de software aprovado.
- [ ] SPF/DKIM/DMARC e filtragem de e-mail.
- [ ] Logs centralizados e alertas para eventos críticos.
- [ ] Plano de resposta a incidentes e contatos de emergência.
- [ ] Treinamento periódico e canal fácil para reportar suspeitas.

### Para o laboratório

- [ ] Executar apenas em VM descartável ou pasta isolada.
- [ ] Nunca usar dados reais, senhas reais ou conta de e-mail principal.
- [ ] Manter `.env` fora do Git e revisar `git status` antes de publicar.
- [ ] Reverter o snapshot ou limpar `sandbox/` ao final.
- [ ] Não adicionar hook global, persistência, evasão ou exfiltração automática.

---

## 6. Mapeamento do laboratório

| Script | O que simula | O que ensina sobre defesa | Limitação intencional |
|---|---|---|---|
| `ransomware/simulador_ransomware.py` | Cifragem em massa, renomeação, nota de resgate | Integridade, extensão suspeita, necessidade de backup, verificação de hash | Chave local, sem persistência, sem C2, só em `sandbox/` |
| `keylogger/keylogger_educacional.py` | Captura de eventos de tecla e log em texto | Escopo, consentimento, indicadores de processo/rede, diferença entre hook local e global | Escopo de janela, visível, sem persistência |
| `keylogger/enviar_log_email.py` | Exfiltração por SMTP | Firewall de saída, proxy, monitoramento de e-mail e rede | Dry-run por padrão, envio manual/opt-in, anexo restrito a `sandbox/` |
| `defesa/monitor_arquivos.py` | FIM e regras de detecção | Baseline, detecção de alteração, resposta a incidentes | Escopo restrito à pasta do laboratório |

---

## 7. Legalidade e ética

- Instalar keylogger ou cifrar arquivos de terceiros sem autorização é
  ilegal e antiético, mesmo que “só para testar”.
- No Brasil, veja a **Lei nº 12.737/2012** (crimes cibernéticos) e a
  **LGPD (Lei nº 13.709/2018)** para dados pessoais.
- Em ambiente corporativo, obtenha aprovação formal, defina escopo e janela de
  teste, e prefira ambientes isolados.
- Se descobrir uma vulnerabilidade real, siga divulgação responsável e não
  explore a falha.

---

## 8. Referências

- NIST SP 800-61 — Incident Handling Guide: <https://csrc.nist.gov/pubs/sp/800/61/r2/final>
- NIST Cybersecurity Framework 2.0: <https://www.nist.gov/cyberframework>
- CISA — #StopRansomware Guide: <https://www.cisa.gov/resources-tools/resources/stopransomware-guide>
- No More Ransom: <https://www.nomoreransom.org/>
- MITRE ATT&CK — T1486: <https://attack.mitre.org/techniques/T1486/>
- MITRE ATT&CK — T1056.001: <https://attack.mitre.org/techniques/T1056/001/>
- Microsoft Defender — Ransomware protection: <https://learn.microsoft.com/defender-endpoint/ransomware-protection>
- Microsoft Sysinternals — Autoruns: <https://learn.microsoft.com/sysinternals/downloads/autoruns>
- Microsoft Sysinternals — Process Explorer: <https://learn.microsoft.com/sysinternals/downloads/process-explorer>
- CERT.br — Segurança para usuários e organizações: <https://www.cert.br/>
- OWASP — Top 10 (aplicações web): <https://owasp.org/www-project-top-ten/>
- Lei nº 12.737/2012: <https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2012/lei/l12737.htm>
- LGPD — Lei nº 13.709/2018: <https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm>
