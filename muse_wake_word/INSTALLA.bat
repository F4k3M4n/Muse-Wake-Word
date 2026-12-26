@echo off
chcp 65001 >nul
title Muse Wake Word - Installazione / Installation
cd /d "%~dp0"
echo ============================================
echo  Muse Wake Word - Installazione / Installation
echo  dev by F4k3M4n
echo ============================================
echo.
echo  1. Italiano
echo  2. English
set /p LINGUA="Lingua / Language [1]: "
if "%LINGUA%"=="2" goto inglese

set LINGUA_CODICE=it
set MODELLO_CARTELLA=modello-it
set MODELLO_ZIP=vosk-model-small-it-0.22.zip
set MODELLO_URL=https://alphacephei.com/vosk/models/vosk-model-small-it-0.22.zip
set MSG_INTERNET=Serve internet solo per questa installazione.
set MSG_PYTHON=Python non trovato. Installalo da https://www.python.org/downloads/
set MSG_PATH=IMPORTANTE: nella prima schermata spunta "Add python.exe to PATH".
set MSG_LIBRERIE=[1/3] Installo le librerie...
set MSG_ERRORE_LIBRERIE=Errore durante l'installazione delle librerie.
set MSG_MODELLO=[2/3] Modello vocale italiano (solo questo)...
set MSG_GIA_PRESENTE=gia' presente, salto il download.
set MSG_DOWNLOAD_FALLITO=Download del modello fallito. Controlla la connessione e riprova.
set MSG_FATTO=[3/3] Fatto.
set MSG_AVVIO=Vuoi che parta da solo a ogni avvio di Windows? (S/N)
set MSG_AVVIO_OK=Avvio automatico attivato. Per toglierlo: Win+R, scrivi shell:startup, cancella "Muse Wake Word".
set MSG_PROSSIMO=Ora fai doppio click su AVVIA.bat, scrivi il nome del tuo assistente nella finestrella, poi tara il pulsante.
goto installa

:inglese
set LINGUA_CODICE=en
set MODELLO_CARTELLA=modello-en
set MODELLO_ZIP=vosk-model-small-en-us-0.15.zip
set MODELLO_URL=https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
set MSG_INTERNET=Internet is only needed for this installation.
set MSG_PYTHON=Python not found. Install it from https://www.python.org/downloads/
set MSG_PATH=IMPORTANT: on the first screen tick "Add python.exe to PATH".
set MSG_LIBRERIE=[1/3] Installing libraries...
set MSG_ERRORE_LIBRERIE=Error while installing libraries.
set MSG_MODELLO=[2/3] English speech model (only this one)...
set MSG_GIA_PRESENTE=already present, skipping download.
set MSG_DOWNLOAD_FALLITO=Model download failed. Check your connection and try again.
set MSG_FATTO=[3/3] Done.
set MSG_AVVIO=Start automatically when Windows starts? (Y/N)
set MSG_AVVIO_OK=Automatic start enabled. To remove it: Win+R, type shell:startup, delete "Muse Wake Word".
set MSG_PROSSIMO=Now double-click AVVIA.bat, write your assistant name in the widget, then calibrate the button.

:installa
echo %MSG_INTERNET%
echo.
where python >nul 2>nul
if errorlevel 1 (
  echo %MSG_PYTHON%
  echo %MSG_PATH%
  pause
  exit /b 1
)

echo %MSG_LIBRERIE%
python -m pip install --upgrade pip
python -m pip install vosk sounddevice pyautogui pillow opencv-python-headless pystray
if errorlevel 1 (
  echo %MSG_ERRORE_LIBRERIE%
  pause
  exit /b 1
)

rem Vecchie versioni: modello italiano nella cartella "modello".
if exist "modello\am\final.mdl" if not exist "modello-it\am\final.mdl" (
  move "modello" "modello-it" >nul
)

rem SOLO il modello della lingua scelta (v3.3): italiano ->
rem solo italiano, inglese -> solo inglese. Se poi cambi
rem lingua nel programma, ti chiede di scaricare solo quello
rem mancante.
echo %MSG_MODELLO%
call :modello %MODELLO_CARTELLA% %MODELLO_ZIP% %MODELLO_URL%
if errorlevel 1 (
  echo %MSG_DOWNLOAD_FALLITO%
  pause
  exit /b 1
)

rem Salva la lingua scelta in config.json senza toccare il
rem resto (nome, taratura, browser restano quelli di prima).
python -c "import json,pathlib; p=pathlib.Path('config.json'); cfg=json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}; cfg['lingua']='%LINGUA_CODICE%'; p.write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf-8')"

echo %MSG_FATTO%
echo.
set /p AVVIO="%MSG_AVVIO% "
if /i "%AVVIO%"=="S" goto avvio_automatico
if /i "%AVVIO%"=="Y" goto avvio_automatico
goto fine

:avvio_automatico
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Startup')+'\Muse Wake Word.lnk'); $s.TargetPath='%~dp0AVVIA.bat'; $s.WorkingDirectory='%~dp0'; $s.WindowStyle=7; $s.Save()"
echo %MSG_AVVIO_OK%

:fine
echo.
echo %MSG_PROSSIMO%
pause
exit /b 0

:modello
rem %1 cartella destinazione, %2 nome zip, %3 URL
if exist "%~1\am\final.mdl" (
  echo %~1 %MSG_GIA_PRESENTE%
  exit /b 0
)
powershell -NoProfile -Command "Invoke-WebRequest -Uri '%~3' -OutFile '%~2'"
if errorlevel 1 exit /b 1
if exist "modello_tmp" rmdir /s /q "modello_tmp"
powershell -NoProfile -Command "Expand-Archive -Path '%~2' -DestinationPath 'modello_tmp' -Force"
if errorlevel 1 exit /b 1
for /d %%D in (modello_tmp\*) do move "%%D" "%~1" >nul
rmdir /s /q modello_tmp
del "%~2"
if exist "%~1\am\final.mdl" exit /b 0
exit /b 1
