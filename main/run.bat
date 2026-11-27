@echo off
cd /d "%~dp0"

title Szkolny Radiowezel Spotify
echo ============================================
echo   Szkolny Zautomatyzowany Radiowezel Spotify
echo ============================================
echo.

:: Uzyto call, aby uniknac zamkniecia skryptu, gdy python to alias/plik .bat
call python --version

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [BLAD KRYTYCZNY] Komenda 'python' zwrocila blad!
    echo Najprawdopodobniej Python nie jest zainstalowany lub nie dodano go do PATH.
    pause
    exit /b 1
)



:: Utworz venv jesli nie istnieje
if not exist "venv\Scripts\activate.bat" (
    echo [1/3] Tworzenie srodowiska wirtualnego. Prosze czekac...
    call python -m venv venv
    if %ERRORLEVEL% NEQ 0 (
        echo [BLAD] Nie udalo sie utworzyc srodowiska wirtualnego!
        pause
        exit /b 1
    )
    echo       Gotowe.
) else (
    echo [1/3] Srodowisko wirtualne juz istnieje. OK.
)

:: Aktywuj venv i zainstaluj zaleznosci
echo [2/3] Instalowanie zaleznosci. Prosze czekac...
call venv\Scripts\activate.bat
call pip install -r ..\requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo [BLAD] Nie udalo sie zainstalowac zaleznosci!
    pause
    exit /b 1
)
echo       Gotowe.

:: Uruchom serwer Flask
echo [3/3] Uruchamianie serwera Flask...
echo.
echo ============================================
echo   Serwer dziala pod adresem:
echo   http://127.0.0.1:5000
echo ============================================
echo   Nacisnij Ctrl+C aby zatrzymac serwer.
echo.

set FLASK_APP=app.py
call python -m flask run

pause