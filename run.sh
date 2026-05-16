#!/bin/bash

# run.sh - Универсальный запуск для Linux/Mac

echo "========================================"
echo "   КОНВЕРТЕР ВАЛЮТ"
echo "========================================"
echo ""

# Создаем папку output
mkdir -p output
echo "✅ Папка output создана"

# Проверяем образ
if [[ -z "$(docker images -q currency-exchanger 2>/dev/null)" ]]; then
    echo "📦 Сборка Docker образа..."
    docker build -t currency-exchanger .
fi

echo ""
echo "🚀 Запуск..."
echo "📁 Файлы будут сохранены в: $(pwd)/output"
echo ""

# Запускаем контейнер
docker run -it --rm -v "$(pwd)/output:/app/output" currency-exchanger

echo ""
echo "✅ Готово! Файлы в папке output"