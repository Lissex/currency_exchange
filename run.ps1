# run.ps1 - Универсальный запуск для Windows
param(
    [string]$Command = ""
)

# Получаем текущую директорию
$CurrentDir = Get-Location

# Создаем папку output
$OutputDir = Join-Path $CurrentDir "output"
if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
    Write-Host "✅ Создана папка: $OutputDir" -ForegroundColor Green
}

# Проверяем существует ли образ
$ImageExists = docker images -q currency-exchanger
if (-not $ImageExists) {
    Write-Host "📦 Сборка Docker образа..." -ForegroundColor Yellow
    docker build -t currency-exchanger .
}

# Запускаем контейнер
Write-Host "🚀 Запуск конвертера валют..." -ForegroundColor Cyan
Write-Host "📁 Файлы будут сохранены в: $OutputDir" -ForegroundColor Gray
Write-Host ""

docker run -it --rm -v "${OutputDir}:/app/output" currency-exchanger

Write-Host ""
Write-Host "✅ Программа завершена. Файлы сохранены в папке output" -ForegroundColor Green