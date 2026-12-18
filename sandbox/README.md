# sandbox/

Esta pasta é a área isolada do laboratório. **Não coloque arquivos reais aqui.**

Conteúdo gerado durante os testes (ignorado pelo Git):

| Caminho | Origem |
|---|---|
| `vitima/` | arquivos fictícios criados por `ransomware/gerar_arquivos_teste.py` |
| `chave_demo.key` | chave Fernet criada pelo simulador de ransomware |
| `metadados_cifragem.json` | mapa dos arquivos cifrados e hashes originais |
| `baseline_integridade.json` | hashes usados pelo monitor de defesa |
| `keylog.txt` | log do keylogger educacional |

Para reiniciar o laboratório:

```powershell
python ransomware/gerar_arquivos_teste.py --limpar
```

Se houver uma cifragem pendente, restaure antes:

```powershell
python ransomware/simulador_ransomware.py decifrar
```

Os arquivos de teste são fictícios e os scripts recusam operar fora desta
pasta. Ainda assim, trate o laboratório como descartável: use uma máquina
virtual ou uma conta de usuário sem dados importantes.
