@echo off
chcp 65001 >nul
title Secure Pass Pro v4.0 - Build Script

echo =====================================================
echo  Secure Pass Pro v4.0 - Building...
echo =====================================================
echo.

:: Get the directory where this batch file is located
:: Получаем директорию, где находится этот bat-файл
:: Отримуємо директорію, де знаходиться цей bat-файл
cd /d "%~dp0"

echo [1/7] Cleaning old builds...
rmdir /s build 2>nul
rmdir /s dist 2>nul
del *.spec 2>nul
echo OK.

echo [2/7] Cleaning Python cache...
rmdir /s __pycache__ 2>nul
rmdir /s .pytest_cache 2>nul
rmdir /s .mypy_cache 2>nul
rmdir /s .ruff_cache 2>nul
rmdir /s .coverage 2>nul
rmdir /s htmlcov 2>nul
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s "%%d" 2>nul
echo OK.

echo [3/7] Cleaning PyInstaller cache...
rmdir /s "%USERPROFILE%\AppData\Local\pyinstaller" 2>nul
rmdir /s "%TEMP%\pyinstaller" 2>nul
echo OK.

echo [4/7] Installing dependencies...
pip install -q --upgrade pip
pip install -q pyinstaller pillow customtkinter cryptography qrcode fpdf2 argon2-cffi psutil requests pykeepass
echo OK.

echo [5/7] Checking required files...
if not exist "main.py" (
    echo [WARNING] main.py not found, using Secure_Pass_Pro.pyw
)
if not exist "Secure_Pass_Pro.pyw" (
    echo [ERROR] Secure_Pass_Pro.pyw not found!
    pause
    exit /b 1
)
if not exist "Icons\icon.ico" (
    echo [WARNING] Icons\icon.ico not found
)
echo OK.

echo [6/7] Building EXE...
pyinstaller ^
  --noconfirm ^
  --onefile ^
  --windowed ^
  --clean ^
  --name "SecurePassPro" ^
  --icon="Icons/icon.ico" ^
  --add-data "Icons/icon.ico;Icons" ^
  --add-data "Icons/app_icon.ico;Icons" ^
  --add-data "Icons/Shield_green.png;Icons" ^
  --add-data "Icons/Shield_red.png;Icons" ^
  --add-data "Icons/Shield_orange.png;Icons" ^
  --add-data "Icons/Shield_yellow.png;Icons" ^
  --add-data "Sounds/Mouse Click.mp3;Sounds" ^
  --add-data "Resources/*;Resources" ^
  --add-data "Resources/DejaVuSansCondensed.ttf;Resources" ^
  --add-data "core;core" ^
  --add-data "gui;gui" ^
  --add-data "security;security" ^
  --add-data "storage;storage" ^
  --add-data "utils;utils" ^
  --add-data "Langs;Langs" ^
  --add-data "Icons;Icons" ^
  --add-data "Sounds;Sounds" ^
  --add-data "Resources;Resources" ^
  --add-data "Resources/*;Resources" ^
  --hidden-import="PIL" ^
  --hidden-import="PIL.Image" ^
  --hidden-import="PIL.ImageTk" ^
  --hidden-import="PIL.ImageDraw" ^
  --hidden-import="PIL.ImageFilter" ^
  --hidden-import="PIL.ImageOps" ^
  --hidden-import="customtkinter" ^
  --hidden-import="tkinter" ^
  --hidden-import="argon2" ^
  --hidden-import="cryptography" ^
  --hidden-import="fpdf" ^
  --hidden-import="qrcode" ^
  --hidden-import="psutil" ^
  --hidden-import="requests" ^
  --hidden-import="sqlcipher3" ^
  --hidden-import="sqlite3" ^
  --hidden-import="ctypes" ^
  --hidden-import="ctypes.wintypes" ^
  --hidden-import="secrets" ^
  --hidden-import="hashlib" ^
  --hidden-import="hmac" ^
  --hidden-import="uuid" ^
  --hidden-import="threading" ^
  --hidden-import="time" ^
  --hidden-import="datetime" ^
  --hidden-import="json" ^
  --hidden-import="os" ^
  --hidden-import="sys" ^
  --hidden-import="re" ^
  --hidden-import="subprocess" ^
  --hidden-import="shutil" ^
  --hidden-import="tempfile" ^
  --hidden-import="platform" ^
  --hidden-import="webbrowser" ^
  --hidden-import="socket" ^
  --hidden-import="ssl" ^
  --hidden-import="urllib" ^
  --hidden-import="urllib.request" ^
  --hidden-import="urllib.parse" ^
  --hidden-import="urllib.error" ^
  --hidden-import="http.client" ^
  --hidden-import="xml" ^
  --hidden-import="xml.etree.ElementTree" ^
  --hidden-import="xml.parsers.expat" ^
  --hidden-import="base64" ^
  --hidden-import="binascii" ^
  --hidden-import="csv" ^
  --hidden-import="io" ^
  --hidden-import="math" ^
  --hidden-import="random" ^
  --hidden-import="string" ^
  --hidden-import="logging" ^
  --hidden-import="logging.handlers" ^
  --hidden-import="traceback" ^
  --hidden-import="inspect" ^
  --hidden-import="importlib" ^
  --hidden-import="importlib.util" ^
  --hidden-import="pkgutil" ^
  --hidden-import="pkg_resources" ^
  --hidden-import="zipfile" ^
  --hidden-import="enum" ^
  --hidden-import="dataclasses" ^
  --hidden-import="weakref" ^
  --hidden-import="gc" ^
  --hidden-import="copy" ^
  --hidden-import="copyreg" ^
  --hidden-import="struct" ^
  --hidden-import="array" ^
  --hidden-import="queue" ^
  --hidden-import="collections" ^
  --hidden-import="collections.abc" ^
  --hidden-import="abc" ^
  --hidden-import="typing" ^
  --hidden-import="typing_extensions" ^
  --collect-all customtkinter ^
  --collect-all qrcode ^
  --collect-all PIL ^
  --collect-all argon2 ^
  --collect-all cryptography ^
  --collect-all fpdf ^
  --collect-all psutil ^
  --collect-all requests ^
  "Secure_Pass_Pro.pyw"

if errorlevel 1 (
    echo.
    echo =====================================================
    echo  [ERROR] Build failed!
    echo =====================================================
    echo.
    echo Possible issues:
    echo 1. Check if all dependencies are installed
    echo 2. Check if Secure_Pass_Pro.pyw exists
    echo 3. Check if Icons folder exists
    echo.
    pause
    exit /b 1
)

echo.
echo [7/7] Build complete!
echo.
echo =====================================================
echo  BUILD SUCCESSFUL!
echo =====================================================
echo.
echo  File: dist\SecurePassPro.exe
echo  Size: 
for %%A in ("dist\SecurePassPro.exe") do echo  %%~zA bytes
echo.
echo  To run: dist\SecurePassPro.exe
echo.
echo =====================================================
pause