@echo off
chcp 65001 >nul
title Secure Pass Pro - Update All

echo =====================================================
echo  Secure Pass Pro v4.0 - Update All
echo =====================================================
echo.

echo [1/4] Updating main repository...
cd /d "C:\Users\Maksi\OneDrive\Рабочий стол\Secure Pass Pro"
git add .
git commit -m "Update: %date% %time%"
git push

if errorlevel 1 (
    echo [ERROR] Failed to update main repository!
    echo Trying with token...
    git push https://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@github.com/Maximka1993271/Password-Generator-Python.git
)

echo.
echo [2/4] Updating Wiki...
cd /d "C:\Users\Maksi\OneDrive\Рабочий стол\Password-Generator-Python.wiki"
git add .
git commit -m "Update Wiki: %date% %time%"
git push

if errorlevel 1 (
    echo [ERROR] Failed to update Wiki!
    echo Trying with token...
    git push https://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@github.com/Maximka1993271/Password-Generator-Python.wiki.git
)

echo.
echo [3/4] Returning to project folder...
cd /d "C:\Users\Maksi\OneDrive\Рабочий стол\Secure Pass Pro"

echo.
echo [4/4] Done!
echo.
echo =====================================================
echo  SUCCESS!
echo =====================================================
echo.
echo  Main repository: https://github.com/Maximka1993271/Password-Generator-Python
echo  Wiki: https://github.com/Maximka1993271/Password-Generator-Python/wiki
echo.
pause