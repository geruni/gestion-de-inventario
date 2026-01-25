@echo off
echo ===================================
echo Ejecutando pruebas del sistema
echo ===================================

REM Activar entorno virtual si existe
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

REM Instalar dependencias de testing
pip install pytest pytest-asyncio httpx --quiet

REM Ejecutar pruebas
echo.
echo Ejecutando pruebas de autenticacion...
python -m pytest tests/test_auth.py -v

echo.
echo Ejecutando pruebas de usuarios...
python -m pytest tests/test_usuarios.py -v

echo.
echo Ejecutando todas las pruebas...
python -m pytest tests/ -v --tb=short

pause
