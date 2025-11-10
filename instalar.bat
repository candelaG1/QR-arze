@echo off
setlocal

echo --- Script de Instalacion y Configuracion ---

rem --- 1. Verificar si Python esta instalado ---
echo Verificando la instalacion de Python...
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Python no esta instalado o no se encuentra en el PATH.
    echo Por favor, instala Python 3 y asegurate de marcar la opcion "Add Python to PATH".
    goto :eof
)
echo Python encontrado.

rem --- 2. Crear Entorno Virtual ---
if not exist venv\ (
    echo Creando entorno virtual en la carpeta 'venv'...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: No se pudo crear el entorno virtual.
        goto :eof
    )
    echo Entorno virtual creado.
) else (
    echo El entorno virtual 'venv' ya existe.
)

rem --- 3. Activar Entorno e Instalar Dependencias ---
echo Activando entorno virtual e instalando dependencias...
call venv\Scripts\activate.bat

rem Una vez activo, podemos llamar a pip directamente
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Hubo un problema al instalar las dependencias.
    goto :eof
)

echo.
echo --- Proceso completado exitosamente --- 
echo El entorno esta listo y las dependencias han sido instaladas.

endlocal
pause
