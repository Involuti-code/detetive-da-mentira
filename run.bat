@echo off
cd /d "%~dp0"
set PORT=8000

if not exist venv (
    echo Criando ambiente virtual...
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt -q

REM Verifica se a porta ja esta em uso
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%PORT%" ^| findstr "LISTENING"') do (
    echo.
    echo [AVISO] A porta %PORT% ja esta em uso pelo processo %%a.
    echo O servidor pode ja estar rodando: http://localhost:%PORT%
    echo.
    choice /C SN /M "Deseja encerrar o processo e reiniciar"
    if errorlevel 2 (
        echo Cancelado. Acesse http://localhost:%PORT% se o jogo ja estiver no ar.
        pause
        exit /b 0
    )
    taskkill /PID %%a /F >nul 2>&1
    timeout /t 2 /nobreak >nul
)

echo.
echo Iniciando Detetive da Mentira em http://localhost:%PORT%
echo Pressione Ctrl+C para parar o servidor.
echo.
uvicorn backend.main:app --reload --host 127.0.0.1 --port %PORT%
