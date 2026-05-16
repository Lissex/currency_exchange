#!/usr/bin/env python3
import requests
import json
from datetime import datetime
import os
import sys

def fetch_rates():
    """Получение курсов валют"""
    try:
        url = "https://www.cbr-xml-daily.ru/daily_json.js"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"❌ Ошибка получения данных: {e}")
        return None

def save_to_file(data=None):
    """Сохранить курсы в файл"""
    if data is None:
        data = fetch_rates()
    
    if data:
        os.makedirs("output", exist_ok=True)
        filename = f"output/rates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Автосохранение: {filename}")
        return filename
    return None

def show_help():
    """Показать список команд"""
    print("\n" + "=" * 60)
    print("📚 ДОСТУПНЫЕ КОМАНДЫ:")
    print("=" * 60)
    print("  list              - показать все курсы валют")
    print("  show USD          - показать курс конкретной валюты")
    print("  convert 100 USD   - конвертация в RUB")
    print("  convert 100 USD EUR - конвертация между любыми валютами")
    print("  save              - сохранить текущие курсы в файл")
    print("  help              - показать эту справку")
    print("  exit              - выход")
    print("=" * 60)

def show_all_rates():
    """Показать все курсы"""
    data = fetch_rates()
    if data:
        valute = data.get("Valute", {})
        print("\n" + "=" * 60)
        print("📊 ВСЕ КУРСЫ ВАЛЮТ:")
        print("=" * 60)
        for code, currency in valute.items():
            print(f"  💱 {code} - {currency['Name']}: {currency['Value']:.4f} ₽")
        print("=" * 60)

def show_currency_rate(currency_code):
    """Показать курс конкретной валюты"""
    data = fetch_rates()
    if data:
        valute = data.get("Valute", {})
        currency_code = currency_code.upper()
        
        if currency_code in valute:
            c = valute[currency_code]
            print("\n" + "=" * 60)
            print(f"💰 {currency_code} - {c['Name']}")
            print("=" * 60)
            print(f"   Курс: {c['Value']:.4f} ₽")
            print(f"   Номинал: {c['Nominal']}")
            if 'Previous' in c:
                change = c['Value'] - c['Previous']
                change_percent = (change / c['Previous']) * 100 if c['Previous'] != 0 else 0
                print(f"   Изменение: {change:+.4f} ₽ ({change_percent:+.2f}%)")
            print("=" * 60)
        else:
            print(f"\n❌ Валюта {currency_code} не найдена")

def convert_currency(amount, from_cur, to_cur):
    """Конвертация валют"""
    data = fetch_rates()
    if not data:
        return
    
    valute = data.get("Valute", {})
    from_cur = from_cur.upper()
    to_cur = to_cur.upper()
    
    print("\n" + "=" * 60)
    print("🔄 РЕЗУЛЬТАТ КОНВЕРТАЦИИ")
    print("=" * 60)
    
    try:
        if from_cur == "RUB":
            if to_cur in valute:
                rate = valute[to_cur]["Value"]
                result = amount / rate
                print(f"   {amount} RUB = {result:.2f} {to_cur}")
            else:
                print(f"❌ Валюта {to_cur} не найдена")
                
        elif to_cur == "RUB":
            if from_cur in valute:
                rate = valute[from_cur]["Value"]
                result = amount * rate
                print(f"   {amount} {from_cur} = {result:.2f} RUB")
            else:
                print(f"❌ Валюта {from_cur} не найдена")
                
        else:
            if from_cur in valute and to_cur in valute:
                rate_from = valute[from_cur]["Value"]
                rate_to = valute[to_cur]["Value"]
                result = (amount * rate_from) / rate_to
                print(f"   {amount} {from_cur} = {result:.2f} {to_cur}")
            else:
                print(f"❌ Одна из валют не найдена: {from_cur} или {to_cur}")
    except Exception as e:
        print(f"❌ Ошибка конвертации: {e}")
    
    print("=" * 60)

def show_main_rates():
    """Показать основные курсы при старте и сохранить"""
    data = fetch_rates()
    if data:
        valute = data.get("Valute", {})
        print("\n" + "=" * 60)
        print("🚀 КОНВЕРТЕР ВАЛЮТ - ЦБ РФ")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        print("\n💰 ОСНОВНЫЕ КУРСЫ:\n")
        
        for code in ["USD", "EUR", "CNY", "GBP", "JPY"]:
            if code in valute:
                c = valute[code]
                print(f"  💱 {code} - {c['Name']}: {c['Value']:.4f} ₽")
        print("=" * 60)
        
        # АВТОСОХРАНЕНИЕ ПРИ ЗАПУСКЕ
        save_to_file(data)
        print("\n✅ Данные автоматически сохранены в папку output/")

def interactive_mode():
    """Интерактивный режим"""
    show_help()
    
    while True:
        cmd = input("\n💡 Введите команду: ").strip().lower()
        
        if cmd == "exit" or cmd == "q":
            print("\n👋 До свидания!")
            break
            
        elif cmd == "help" or cmd == "h":
            show_help()
            
        elif cmd == "list" or cmd == "l":
            show_all_rates()
            show_help()
            
        elif cmd == "save":
            filename = save_to_file()
            if filename:
                print(f"✅ Курсы сохранены в {filename}")
            show_help()
            
        elif cmd.startswith("show "):
            parts = cmd.split()
            if len(parts) == 2:
                show_currency_rate(parts[1])
            else:
                print("\n❌ Использование: show USD")
            show_help()
            
        elif cmd.startswith("convert "):
            parts = cmd.split()
            try:
                amount = float(parts[1])
                from_cur = parts[2]
                to_cur = parts[3] if len(parts) > 3 else "RUB"
                convert_currency(amount, from_cur, to_cur)
            except (ValueError, IndexError):
                print("\n❌ Неверный формат. Примеры:")
                print("   convert 100 USD")
                print("   convert 100 USD EUR")
            show_help()
            
        else:
            print("\n❌ Неизвестная команда!")
            show_help()

if __name__ == "__main__":
    show_main_rates()      # Показывает курсы + АВТОСОХРАНЕНИЕ
    interactive_mode()     # Интерактивный режим с командой save