# images/

Pasta de imagens do projeto.

## Imagens já incluídas

| Arquivo | Descrição |
|---|---|
| `arquitetura.svg` | Diagrama da arquitetura do laboratório (gerado para este projeto) |
| `curso_ransomware_parte1.png` | Captura do código de referência do curso: geração de chave, carga da chave e cifragem de um arquivo |
| `curso_ransomware_parte2.png` | Captura do código de referência do curso: busca de arquivos e criação da mensagem de resgate |
| `curso_ransomware_parte3.png` | Captura do código de referência do curso: função `main()` e chamada das etapas |

As três capturas do curso são o ponto de partida didático. O simulador deste
repositório evolui aquele exemplo com isolamento em `sandbox/`, restauração
verificada por hash, metadados, recusa de caminhos externos e foco em detecção.

## Capturas sugeridas do laboratório

Você pode adicionar capturas de tela dos seus próprios testes nesta pasta:

| Arquivo | O que capturar |
|---|---|
| `01-estrutura.png` | árvore de diretórios do projeto |
| `02-arquivos-antes.png` | `sandbox/vitima` antes da cifragem |
| `03-cifragem.png` | terminal após `simulador_ransomware.py cifrar` |
| `04-nota-resgate.png` | conteúdo de `LEIA_ISSO.txt` |
| `05-monitor-integridade.png` | saída de `monitor_arquivos.py verificar` |
| `06-keylogger.png` | janela do keylogger educacional |
| `07-email-dry-run.png` | saída de `enviar_log_email.py --dry-run` |
| `08-restauracao.png` | terminal após `simulador_ransomware.py decifrar` |

Dicas:

- remova ou desfoque nomes de usuário e caminhos pessoais;
- não mostre credenciais, tokens ou o conteúdo do `.env`;
- use somente dados fictícios nas capturas;
- prefira PNG e mantenha as imagens abaixo de ~500 KB.
