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

:: Переход в папку проекта
cd /d "%~dp0"

echo 📂 Текущая папка: %cd%
echo 📄 Отчёт будет сохранён в: %REPORT_FILE%
echo.

:: Инициализация счетчиков проблем
set PROBLEMS=0
set WARNINGS=0

:: ========================================
:: 1. Поиск голых except Exception
:: ========================================
echo [1/6] Поиск "except Exception"... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
findstr /s /n /i /c:"except Exception" *.py >> %REPORT_FILE% 2>nul
if %errorlevel%==0 (
    echo ❌ Найдены "except Exception" >> %REPORT_FILE%
    echo ❌ Найдены "except Exception"
    set /a PROBLEMS+=1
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
    set /a PROBLEMS+=1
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
    set /a WARNINGS+=1
) else (
    echo ✅ Не найдено >> %REPORT_FILE%
    echo ✅ Не найдено
)
echo. >> %REPORT_FILE%
echo.

:: ========================================
:: 4. Поиск except с pass (пустые блоки)
:: ========================================
echo [4/6] Поиск пустых except блоков... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
set EMPTY_FOUND=0
for /f "delims=" %%i in ('findstr /s /n /i /c:"except" *.py') do (
    set "line=%%i"
    setlocal enabledelayedexpansion
    echo !line! | findstr /i /c:"pass" >nul
    if !errorlevel!==0 (
        echo !line! >> %REPORT_FILE%
        set EMPTY_FOUND=1
    )
    endlocal
)
if %EMPTY_FOUND%==1 (
    echo ❌ Найдены пустые except блоки (pass) >> %REPORT_FILE%
    echo ❌ Найдены пустые except блоки (pass)
    set /a PROBLEMS+=1
) else (
    echo ✅ Пустых except блоков не найдено >> %REPORT_FILE%
    echo ✅ Пустых except блоков не найдено
)
echo. >> %REPORT_FILE%
echo.

:: ========================================
:: 5. Поиск слишком общих исключений
:: ========================================
echo [5/6] Поиск слишком общих исключений... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
echo Следующие исключения могут быть слишком общими: >> %REPORT_FILE%
findstr /s /n /i /c:"except OSError" *.py >> %REPORT_FILE% 2>nul
findstr /s /n /i /c:"except IOError" *.py >> %REPORT_FILE% 2>nul
findstr /s /n /i /c:"except ValueError" *.py >> %REPORT_FILE% 2>nul
echo.
echo 💡 Рекомендация: уточняйте типы исключений где возможно >> %REPORT_FILE%
echo. >> %REPORT_FILE%

:: ========================================
:: 6. Поиск неправильного порядка except
:: ========================================
echo [6/6] Поиск проблемного порядка except... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
findstr /s /n /i /c:"except Exception" *.py | findstr /i /c:"except.*:" >> %REPORT_FILE% 2>nul
if %errorlevel%==0 (
    echo ⚠️ Возможны проблемы с порядком except >> %REPORT_FILE%
    echo ⚠️ Возможны проблемы с порядком except
    set /a WARNINGS+=1
) else (
    echo ✅ Порядок except корректен >> %REPORT_FILE%
    echo ✅ Порядок except корректен
)
echo. >> %REPORT_FILE%

:: ========================================
:: ДОПОЛНИТЕЛЬНЫЕ ПРОВЕРКИ
:: ========================================

:: 7. Поиск "except:" с пробелами
echo [7/7] Поиск "except :"... >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
findstr /s /n /i /r "except[ ]*:" *.py >> %REPORT_FILE% 2>nul
if %errorlevel%==0 (
    echo ⚠️ Найдены подозрительные except >> %REPORT_FILE%
) else (
    echo ✅ Не найдено >> %REPORT_FILE%
)
echo. >> %REPORT_FILE%

:: ========================================
:: СТАТИСТИКА ПО ФАЙЛАМ
:: ========================================
echo 📊 СТАТИСТИКА ПО ФАЙЛАМ >> %REPORT_FILE%
echo ---------------------------------------- >> %REPORT_FILE%
echo. >> %REPORT_FILE%
echo Файлы с наибольшим количеством обработчиков исключений: >> %REPORT_FILE%
for /f "tokens=1,2 delims=:" %%a in ('findstr /s /n /i /c:"except" *.py ^| find /c /v ""') do (
    echo %%a >> %REPORT_FILE%
)
echo. >> %REPORT_FILE%

:: ========================================
:: ИТОГ
:: ========================================
echo ========================================
echo   ПРОВЕРКА ЗАВЕРШЕНА
echo ========================================
echo.
echo 📊 РЕЗУЛЬТАТЫ:
echo    🔴 Критических проблем: %PROBLEMS%
echo    🟡 Предупреждений: %WARNINGS%
echo.
echo 📄 Полный отчёт: %REPORT_FILE%
echo.
echo 💡 Рекомендации:
if %PROBLEMS% GTR 0 (
    echo    - Замените голые 'except Exception' на конкретные типы
    echo    - Добавьте логирование в пустые except блоки
)
if %WARNINGS% GTR 0 (
    echo    - Уточните типы исключений где это возможно
    echo    - Проверьте порядок обработчиков исключений
)
echo.
echo ========================================

:: ⭐⭐⭐ ЖДЁМ НАЖАТИЯ КЛАВИШИ ⭐⭐⭐
echo Нажмите любую клавишу, чтобы закрыть окно...
pause > nul