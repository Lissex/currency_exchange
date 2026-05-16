@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ========================================
echo    КОНВЕРТЕР ВАЛЮТ
echo ========================================
echo.

REM Создаем папку output
if not exist "output" mkdir output
echo ✅ Папка output создана

REM Проверяем образ
docker images -q currency-exchanger >nul
if errorlevel 1 (
    echo 📦 Сборка Docker образа...
    docker build -t currency-exchanger .
)

echo.
echo 🚀 Запуск...
echo 📁 Файлы будут сохранены в: %cd%\output
echo.

REM Запускаем контейнер
docker run -it --rm -v "%cd%\output:/app/output" currency-exchanger

echo.
echo ✅ Готово! Файлы в папке output
pause