@echo off
title AgroRisk AI - Stand Runner (Festival NEXT FIAP)
color 0A
cls
echo ====================================================================
echo             AGRORISK AI - FESTIVAL NEXT FIAP 2026
echo             Challenge Sompo Seguros - Demonstracao no Estande
echo ====================================================================
echo.
echo [1/3] Verificando ambiente Python...
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERRO] Python nao foi encontrado no PATH.
    pause
    exit /b 1
)

echo [2/3] Inicializando Servidor Backend (FastAPI)...
start "AgroRisk Backend (FastAPI)" cmd /k "python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"

echo [AGUARDE] Aguardando API inicializar (3 segundos)...
timeout /t 3 > nul

echo [3/3] Inicializando Dashboard Interativo (Streamlit)...
start "AgroRisk Dashboard (Streamlit)" cmd /k "streamlit run dashboard/app.py --server.port 8501"

echo.
echo ====================================================================
echo [SUCESSO] AgroRisk AI pronto para demonstracao!
echo - API FastAPI:    http://127.0.0.1:8000/docs
echo - Dashboard UI:   http://127.0.0.1:8501
echo ====================================================================
echo.
