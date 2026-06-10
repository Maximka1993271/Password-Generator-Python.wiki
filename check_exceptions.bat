@echo off
chcp 65001 >nul
title Check Exceptions in Secure Pass Pro

:: Создаём папку для отчётов (если нет)
if not exist ".\exception_reports" mkdir ".\exception_reports"

:: Генерируем имя файла с датой и временем
set TIMESTAMP=%date:~-10,2%%date:~-7,2%%date:~-4,4%_%time:~0,2%%time:~3,2%%time:~6,2%
set TIMESTAMP=%TIMESTAMP: =0%
set TIMESTAMP=%TIMESTAMP::=%
set REPORT_FILE=".\exception_reports\exception_report_%TIMESTAMP%.txt"

echo ========================================
echo   Проверка обработчиков исключений
echo ========================================
echo.

:: Переход в папку проекта (куда помещён bat-файл)
cd /d "%~dp0"

echo 📂 Текущая папка: %cd%
echo 📄 Отчёт будет сохранён в: %REPORT_FILE%
echo.

:: ========================================
:: 1. Поиск голых except Exception
:: ========================================
echo [1/6] Поиск "except Exception"... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
findstr /s /n /i /c:"except Exception" *.py >> %REPORT_FILE% 2>nul
if %errorlevel%==0 (
    echo ❌ Найдены "except Exception" >> %REPORT_FILE%
    echo ❌ Найдены "except Exception"
) else (
    echo ✅ Не найдено >> %REPORT_FILE%
    echo ✅ Не найдено
)
echo. >> %REPORT_FILE%
echo.

:: ========================================
:: 2. Поиск голых except:
:: ========================================
echo [2/6] Поиск "except:" (без указания типа)... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
findstr /s /n /i /r "except:$" *.py >> %REPORT_FILE% 2>nul
if %errorlevel%==0 (
    echo ❌ Найдены голые except >> %REPORT_FILE%
    echo ❌ Найдены голые except
) else (
    echo ✅ Не найдено >> %REPORT_FILE%
    echo ✅ Не найдено
)
echo. >> %REPORT_FILE%
echo.

:: ========================================
:: 3. Поиск except Exception as e
:: ========================================
echo [3/6] Поиск "except Exception as"... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
findstr /s /n /i /c:"except Exception as" *.py >> %REPORT_FILE% 2>nul
if %errorlevel%==0 (
    echo ⚠️ Найдены "except Exception as" >> %REPORT_FILE%
    echo ⚠️ Найдены "except Exception as"
) else (
    echo ✅ Не найдено >> %REPORT_FILE%
    echo ✅ Не найдено
)
echo. >> %REPORT_FILE%
echo.

:: ========================================
:: 4. Поиск pass в except блоке
:: ========================================
echo [4/6] Поиск "except.*pass"... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
findstr /s /n /i /c:"except" *.py | findstr /i /c:"pass" >> %REPORT_FILE% 2>nul
if %errorlevel%==0 (
    echo ❌ Найдены except с pass >> %REPORT_FILE%
    echo ❌ Найдены except с pass
) else (
    echo ✅ Не найдено >> %REPORT_FILE%
    echo ✅ Не найдено
)
echo. >> %REPORT_FILE%
echo.

:: ========================================
:: 5. Поиск слишком общих исключений
:: ========================================
echo [5/6] Поиск OSError/IOError/ValueError... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
findstr /s /n /i /c:"except OSError" *.py >> %REPORT_FILE% 2>nul
findstr /s /n /i /c:"except IOError" *.py >> %REPORT_FILE% 2>nul
findstr /s /n /i /c:"except ValueError" *.py >> %REPORT_FILE% 2>nul
echo. >> %REPORT_FILE%
echo.

:: ========================================
:: 6. Поиск неправильного порядка except
:: ========================================
echo [6/6] Поиск проблемного порядка except... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
findstr /s /n /i /c:"except Exception" *.py | findstr /i /c:"except.*:" >> %REPORT_FILE% 2>nul
echo. >> %REPORT_FILE%
echo.

:: ========================================
:: ИТОГ
:: ========================================
echo ========================================
echo   ПРОВЕРКА ЗАВЕРШЕНА
echo ========================================
echo.
echo 📄 Отчёт сохранён: %REPORT_FILE%
echo.

:: ⭐⭐⭐ ЖДЁМ НАЖАТИЯ КЛАВИШИ ⭐⭐⭐
echo Нажмите любую клавишу, чтобы закрыть окно...
pause > nul