@echo off
chcp 65001 >nul
title Fallout 2 Ultimate Wasteland 2026
echo Перед публикацией проверьте сводку и подтвердите тег. Enter оставит пакет на диске.
py -3 "%~dp0tools\publish_update.py" --publish
if errorlevel 1 echo Сборка или публикация не завершена. Проверьте сообщения выше.
pause
