# Executa o fluxo completo do laboratorio de ransomware.
# Uso: .\demo.ps1
# Requer Python 3.10+ e as dependencias de requirements.txt.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

# Garante acentos corretos no Windows PowerShell 5.1 e no Python.
$env:PYTHONUTF8 = "1"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$Python = "python"
if (Test-Path ".venv\Scripts\python.exe") {
    $Python = ".venv\Scripts\python.exe"
}

function Executar {
    param([string[]]$Argumentos)
    & $Python @Argumentos
    if ($LASTEXITCODE -ne 0) {
        throw "Comando falhou: $Python $($Argumentos -join ' ')"
    }
}

function Secao {
    param([string]$Titulo)
    Write-Host "`n=== $Titulo ===" -ForegroundColor Cyan
}

Secao "1. Gerando arquivos ficticios"
Executar @("ransomware/gerar_arquivos_teste.py", "--limpar")

Secao "2. Criando baseline de integridade"
Executar @("defesa/monitor_arquivos.py", "baseline")

Secao "3. Simulando a cifragem"
Executar @("ransomware/simulador_ransomware.py", "cifrar")

Secao "4. Verificando alteracoes"
Executar @("defesa/monitor_arquivos.py", "verificar")

Secao "5. Procurando indicadores de ransomware"
Executar @("defesa/monitor_arquivos.py", "indicadores")

Secao "6. Lendo a nota de resgate"
Get-Content "sandbox/vitima/LEIA_ISSO.txt" -Encoding UTF8

Secao "7. Restaurando os arquivos"
Executar @("ransomware/simulador_ransomware.py", "decifrar")

Secao "8. Confirmando a restauracao"
Executar @("defesa/monitor_arquivos.py", "verificar")

Write-Host "`n[ok] Demonstracao concluida." -ForegroundColor Green
