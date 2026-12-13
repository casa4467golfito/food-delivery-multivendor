@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
    echo Python no esta instalado. Instala Python 3.12 y vuelve a intentarlo.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 (
        echo No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo No se pudieron instalar las dependencias de Django.
    pause
    exit /b 1
)

if not exist ".env" copy ".env.example" ".env" >nul

findstr /X /C:"DATABASE_URL=postgresql://enatega:enatega-local@127.0.0.1:5432/enatega_dev" ".env" >nul
if errorlevel 1 goto migrate

where docker >nul 2>nul
if errorlevel 1 goto migrate

call :ensure_docker
if errorlevel 1 goto migrate

for /f "delims=" %%P in ('powershell -NoProfile -Command "$port = 5432; while ($port -lt 5500) { $listener = [System.Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, $port); try { $listener.Start(); $listener.Stop(); Write-Output $port; break } catch { $listener.Stop(); $port++ } }"') do set "POSTGRES_PORT=%%P"
if not defined POSTGRES_PORT (
    echo No se encontro un puerto libre entre 5432 y 5499 para PostgreSQL.
    pause
    exit /b 1
)
set "DATABASE_URL=postgresql://enatega:enatega-local@127.0.0.1:%POSTGRES_PORT%/enatega_dev"

echo PostgreSQL usara el puerto local %POSTGRES_PORT%.
echo Iniciando PostgreSQL con Docker Compose...
docker compose up -d db
if errorlevel 1 (
    echo No se pudo iniciar PostgreSQL con Docker Compose.
    echo Revisa Docker Desktop y vuelve a intentarlo.
    pause
    exit /b 1
)

echo Esperando a que PostgreSQL este listo...
set /a postgres_attempts=0
:wait_for_postgres
docker compose exec -T db pg_isready -U enatega -d enatega_dev >nul 2>&1
if not errorlevel 1 goto migrate
set /a postgres_attempts+=1
if %postgres_attempts% GEQ 30 (
    echo PostgreSQL no estuvo listo despues de 60 segundos.
    echo Revisa los logs con: docker compose logs db
    pause
    exit /b 1
)
timeout /t 2 /nobreak >nul
goto wait_for_postgres

:migrate
python manage.py migrate
if errorlevel 1 (
    echo No se pudo conectar a PostgreSQL.
    echo Inicia Docker Desktop o configura una instancia PostgreSQL en backend\.env.
    pause
    exit /b 1
)

python manage.py seed_demo_users
if errorlevel 1 (
    pause
    exit /b 1
)

python manage.py seed_single_vendor_demo
if errorlevel 1 (
    pause
    exit /b 1
)

python manage.py seed_multivendor_demo
if errorlevel 1 (
    pause
    exit /b 1
)

echo.
echo API lista en http://127.0.0.1:8000/graphql
echo Para detenerla, presiona Ctrl+C.
python manage.py runserver 0.0.0.0:8000
exit /b %ERRORLEVEL%

:ensure_docker
docker info >nul 2>&1
if not errorlevel 1 exit /b 0

echo Docker esta instalado pero no esta iniciado. Abriendo Docker Desktop...
if exist "%ProgramFiles%\Docker\Docker\Docker Desktop.exe" (
    start "" "%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
) else if exist "%LOCALAPPDATA%\Programs\Docker\Docker\Docker Desktop.exe" (
    start "" "%LOCALAPPDATA%\Programs\Docker\Docker\Docker Desktop.exe"
) else (
    echo No se encontro Docker Desktop. Inicia Docker Desktop manualmente.
    exit /b 1
)

set /a docker_attempts=0
:wait_for_docker
docker info >nul 2>&1
if not errorlevel 1 (
    echo Docker esta listo.
    exit /b 0
)
set /a docker_attempts+=1
if %docker_attempts% GEQ 60 (
    echo Docker Desktop no estuvo listo despues de 5 minutos.
    echo Abre Docker Desktop, espera a que indique que esta funcionando y reintenta.
    exit /b 1
)
timeout /t 5 /nobreak >nul
goto wait_for_docker
