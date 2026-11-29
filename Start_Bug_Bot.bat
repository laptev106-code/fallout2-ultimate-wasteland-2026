@echo off
chcp 65001 >nul
title Fallout 2 Ultimate 2026 - Telegram Bug Reporter Bot (@fallout2_ult_support_bot)
cd /d "%~dp0"

echo ========================================================================
echo   Telegram Bug Reporter Bot (@fallout2_ult_support_bot)
echo ========================================================================

if not exist "tools\bug_reporter_bot\config.json" (
    echo [ERROR] Не найден файл конфигурации: tools\bug_reporter_bot\config.json
    echo Скопируйте tools\bug_reporter_bot\config.example.json в tools\bug_reporter_bot\config.json
    echo и укажите bot_token от @BotFather и свой admin_chat_id.
    pause
    exit /b 1
)

where py >nul 2>&1
if %ERRORLEVEL%==0 (
    py -u "tools\bug_reporter_bot\bot.py"
) else (
    where python >nul 2>&1
    if %ERRORLEVEL%==0 (
        python -u "tools\bug_reporter_bot\bot.py"
    ) else (
        echo [ERROR] Python 3 не найден в PATH. Установите Python 3 и повторите запуск.
        pause
        exit /b 1
    )
)

echo.
echo [INFO] Бот остановлен.
pause
