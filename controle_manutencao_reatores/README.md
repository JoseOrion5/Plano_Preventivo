# Controle de Manutenção de Reatores (Protótipo)

Protótipo de front-end desktop (Windows) em Python + Flet, com tema escuro estilo SCADA e dados mock em memória.

## Requisitos

- Python 3.11+ (recomendado)

## Ambiente virtual (venv)

```powershell
cd "c:\Users\orion\Documents\GitHub\Eng Preventiva"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## Instalação de dependências

```powershell
pip install -r .\controle_manutencao_reatores\requirements.txt
```

## Execução

```powershell
flet run .\controle_manutencao_reatores\app.py
```

Se o PowerShell mostrar que `flet` “não é reconhecido”, use uma destas opções:

```powershell
# (Recomendado) Ative a venv e execute novamente
.\.venv\Scripts\Activate.ps1
flet run .\controle_manutencao_reatores\app.py
```

```powershell
# Ou execute diretamente o flet.exe instalado no perfil do usuário
& "$env:APPDATA\Python\Python314\Scripts\flet.exe" run .\controle_manutencao_reatores\app.py
```

## Empacotar (opcional)

```powershell
flet pack .\controle_manutencao_reatores\app.py
```
