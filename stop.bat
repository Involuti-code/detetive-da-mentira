@echo off
echo Encerrando servidor na porta 8000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000" ^| findstr "LISTENING"') do (
    taskkill /PID %%a /F
    echo Processo %%a encerrado.
)
echo Pronto.
