@echo off
setlocal
set "APP_URL="
title Iniciar Enatega

:menu
cls
echo ========================================
echo         INICIAR ENATEGA
echo ========================================
echo.
echo  1. Web de pedidos
echo  2. Panel multivendedor
echo  3. Panel monovendedor
echo  4. Aplicacion de tienda (Expo)
echo  5. App de cliente (Expo)
echo  6. App de repartidor (Expo)
echo  7. Iniciar backend local (Django)
echo  0. Salir
echo.
choice /C 12345670 /N /M "Selecciona una opcion: "
if errorlevel 8 exit /b 0
if errorlevel 7 goto backend
if errorlevel 6 goto rider
if errorlevel 5 goto customer
if errorlevel 4 goto store
if errorlevel 3 goto single_admin
if errorlevel 2 goto multi_admin
if errorlevel 1 goto web
goto menu

:backend
if not exist "%~dp0backend\start.bat" (
    echo.
    echo No se encontro backend\start.bat.
    pause
    goto menu
)
start "Enatega Django API" /D "%~dp0backend" cmd /k start.bat
echo.
echo Backend iniciado en otra ventana.
echo Espera a que indique "API lista" antes de abrir un panel o app.
pause
goto menu

:web
set "APP_DIR=enatega-multivendor-web"
set "APP_NAME=Web de pedidos"
set "APP_RUNTIME_BIN=next.cmd"
set "START_COMMAND=npm run dev -- --port 3000"
set "APP_URL=http://localhost:3000"
goto launch

:multi_admin
set "APP_DIR=enatega-multivendor-admin"
set "APP_NAME=Panel multivendedor"
set "APP_RUNTIME_BIN=next.cmd"
set "START_COMMAND=npm run dev -- --port 3001"
set "APP_URL=http://localhost:3001"
goto launch

:single_admin
set "APP_DIR=enatega-singlevendor-admin"
set "APP_NAME=Panel monovendedor"
set "APP_RUNTIME_BIN=next.cmd"
set "START_COMMAND=npm run dev -- --port 3002"
set "APP_URL=http://localhost:3002"
goto launch

:store
set "APP_DIR=enatega-multivendor-store"
set "APP_NAME=Aplicacion de tienda"
set "APP_RUNTIME_BIN=expo.cmd"
set "START_COMMAND=npm start -- --dev-client --tunnel --clear --port 8082"
set "APP_CONNECTION_MODE=tunnel"
set "APP_URL="
goto launch

:customer
set "APP_DIR=enatega-multivendor-app"
set "APP_NAME=App de cliente"
set "APP_RUNTIME_BIN=expo.cmd"
set "START_COMMAND=npm start -- --dev-client --lan"
set "APP_CONNECTION_MODE=lan"
set "APP_URL="
goto launch

:rider
set "APP_DIR=enatega-multivendor-rider"
set "APP_NAME=App de repartidor"
set "APP_RUNTIME_BIN=expo.cmd"
set "START_COMMAND=npm start -- --dev-client --lan"
set "APP_CONNECTION_MODE=lan"
set "APP_URL="
goto launch

:launch
where node >nul 2>nul
if errorlevel 1 (
    echo.
    echo No se encontro Node.js. Instalalo y vuelve a ejecutar este archivo.
    pause
    goto menu
)

where npm >nul 2>nul
if errorlevel 1 (
    echo.
    echo No se encontro npm. Reinstala Node.js y vuelve a ejecutar este archivo.
    pause
    goto menu
)

if not exist "%~dp0%APP_DIR%\package.json" (
    echo.
    echo No se encontro el modulo "%APP_DIR%".
    pause
    goto menu
)

pushd "%~dp0%APP_DIR%"

if exist "node_modules\.bin\%APP_RUNTIME_BIN%" goto check_extra_dependency
goto install_app_dependencies

:check_extra_dependency
if /I not "%APP_DIR%"=="enatega-multivendor-store" goto dependencies_ready
if exist "node_modules\@expo\ngrok" goto dependencies_ready

:install_app_dependencies
echo.
echo Faltan dependencias para %APP_NAME%.
choice /C SN /N /M "Deseas instalarlas ahora con npm ci? [S/N] "
if errorlevel 2 (
    popd
    goto menu
)
call npm ci
if errorlevel 1 (
    echo.
    echo No se pudieron instalar las dependencias.
    popd
    pause
    goto menu
)

:dependencies_ready

if defined APP_URL goto launch_web

echo.
echo Iniciando %APP_NAME%...
if not defined APP_URL (
    echo Abre el QR o la URL que aparezca en esta ventana con la app Enatega instalada.
    echo Expo Go no es compatible; manten abierta esta ventana mientras uses la app.
    if /I "%APP_CONNECTION_MODE%"=="tunnel" (
        echo La conexion usa un tunel; el telefono y este equipo necesitan internet.
    ) else (
        echo La conexion LAN requiere que el telefono y este equipo esten en la misma red.
    )
)
echo Para detenerlo, presiona Ctrl+C.
echo.
call %START_COMMAND%
set "APP_EXIT_CODE=%ERRORLEVEL%"
popd

echo.
if not "%APP_EXIT_CODE%"=="0" echo El programa termino con el codigo %APP_EXIT_CODE%.
pause
goto menu

:launch_web
if exist ".next\dev\lock" (
    powershell -NoProfile -Command "$path = Join-Path (Get-Location) '.next\dev\lock'; try { $stream = [System.IO.File]::Open($path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None); $stream.Dispose(); exit 0 } catch { exit 1 }" >nul 2>&1
    if errorlevel 1 (
        echo.
        echo %APP_NAME% ya esta iniciado. Esperando a que responda...
        goto wait_for_web
    )
)

echo.
echo Iniciando %APP_NAME% en %APP_URL%...
start "%APP_NAME%" /D "%CD%" cmd /k "%START_COMMAND%"

:wait_for_web
set /a WEB_WAIT=0
:check_web
powershell -NoProfile -Command "try { $response = Invoke-WebRequest -Uri '%APP_URL%' -UseBasicParsing -TimeoutSec 2; if ($response.StatusCode -lt 500) { exit 0 } } catch { exit 1 }; exit 1" >nul 2>&1
if not errorlevel 1 goto web_ready
set /a WEB_WAIT+=1
if %WEB_WAIT% GEQ 60 goto web_start_failed
timeout /t 2 /nobreak >nul
goto check_web

:web_ready
echo.
echo %APP_NAME% esta listo. Abriendo %APP_URL%...
start "" "%APP_URL%"
popd
pause
goto menu

:web_start_failed
echo.
echo No se pudo confirmar que %APP_NAME% respondiera en %APP_URL%.
echo Revisa la ventana del servidor para ver el error de inicio.
popd
pause
goto menu
