import requests
import json
from decimal import Decimal
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from ..infrastructure.exceptions import APIConnectionError, APIResponseError


class BaseAPIClient:
    """Базовый класс для API клиентов"""
    
    def __init__(self, cache_ttl_minutes: int = 60):
        self.cache_file = Path("/tmp/currency_cache.json")
        self.cache_ttl = timedelta(minutes=cache_ttl_minutes)
    
    def _load_from_cache(self) -> Optional[dict]:
        """Загружает данные из кэша"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r') as f:
                    cache_data = json.load(f)
                    cache_time = datetime.fromisoformat(cache_data['timestamp'])
                    if datetime.now() - cache_time < self.cache_ttl:
                        return cache_data['data']
            except (json.JSONDecodeError, KeyError, ValueError):
                pass
        return None
    
    def _save_to_cache(self, data: dict):
        """Сохраняет данные в кэш"""
        cache_data = {
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(cache_data, f)
        except IOError:
            pass


class CBRAPIClient(BaseAPIClient):
    """Клиент для API Центробанка РФ (основной)"""
    
    BASE_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
    
    def fetch_rates(self) -> dict:
        """Получение курсов с основного API"""
        try:
            response = requests.get(self.BASE_URL, timeout=10)
            response.raise_for_status()
            data = response.json()
            parsed_data = self._parse_response(data)
            self._save_to_cache(parsed_data)
            return parsed_data
        except Exception as e:
            raise APIConnectionError(f"CBR API failed: {e}")
    
    def _parse_response(self, data: dict) -> dict:
        try:
            # Исправленная обработка даты
            date_str = data["Date"]
            if 'Z' in date_str:
                date_str = date_str.replace('Z', '+00:00')
            if '+' in date_str:
                date_str = date_str.split('+')[0]
            
            parsed_date = datetime.fromisoformat(date_str)
            
            return {
                "date": parsed_date,
                "base_currency": "RUB",
                "rates": {
                    currency_code: {
                        "name": currency_data["Name"],
                        "rate": Decimal(str(currency_data["Value"])),
                        "nominal": currency_data["Nominal"],
                        "previous_rate": Decimal(str(currency_data.get("Previous", 0)))
                    }
                    for currency_code, currency_data in data.get("Valute", {}).items()
                }
            }
        except (KeyError, TypeError, ValueError) as e:
            raise APIResponseError(f"Failed to parse CBR API response: {e}")


class ExchangeRateAPIClient(BaseAPIClient):
    """Резервный API клиент (ExchangeRate-API)"""
    
    BASE_URL = "https://api.exchangerate-api.com/v4/latest/"
    
    def fetch_rates(self, base_currency: str = "USD") -> dict:
        """Получение курсов с резервного API"""
        try:
            url = f"{self.BASE_URL}{base_currency}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            return self._parse_response(data)
        except Exception as e:
            raise APIConnectionError(f"ExchangeRate API failed: {e}")
    
    def _parse_response(self, data: dict) -> dict:
        try:
            currency_names = {
                "USD": "Доллар США",
                "EUR": "Евро",
                "CNY": "Китайский юань",
                "GBP": "Фунт стерлингов",
                "JPY": "Японская иена",
                "CHF": "Швейцарский франк",
                "CAD": "Канадский доллар",
                "AUD": "Австралийский доллар",
                "RUB": "Российский рубль",
            }
            
            rates = {}
            base = data.get("base", "USD")
            rub_rate = Decimal(str(data.get("rates", {}).get("RUB", 1)))
            
            for currency_code, rate in data.get("rates", {}).items():
                # Конвертируем все курсы к RUB
                if currency_code == "RUB":
                    continue
                    
                if base == "USD":
                    # Курс RUB к USD
                    rate_to_rub = Decimal(str(rate)) / rub_rate if rub_rate != 0 else Decimal("0")
                else:
                    rate_to_rub = Decimal(str(rate))
                
                rates[currency_code] = {
                    "name": currency_names.get(currency_code, currency_code),
                    "rate": rate_to_rub,
                    "nominal": 1,
                    "previous_rate": Decimal("0")
                }
            
            return {
                "date": datetime.now(),
                "base_currency": "RUB",
                "rates": rates
            }
        except (KeyError, TypeError, ValueError) as e:
            raise APIResponseError(f"Failed to parse ExchangeRate API response: {e}")


class ResilientAPIClient:
    """Устойчивый API клиент с fallback и кэшем"""
    
    def __init__(self):
        self.primary_client = CBRAPIClient()
        self.fallback_client = ExchangeRateAPIClient()
        self.use_fallback = False
    
    def fetch_rates(self) -> dict:
        """Пытается получить данные с основного API, при ошибке использует fallback"""
        
        # Пробуем получить данные из кэша
        cached_data = self.primary_client._load_from_cache()
        
        try:
            # Пытаемся использовать основной API
            data = self.primary_client.fetch_rates()
            self.use_fallback = False
            return data
            
        except (APIConnectionError, APIResponseError) as e:
            print(f"⚠️  Основной API недоступен: {e}")
            
            # Пробуем fallback API
            try:
                print("🔄 Переключение на резервный API...")
                data = self.fallback_client.fetch_rates()
                self.use_fallback = True
                print("✅ Данные получены из резервного источника")
                return data
                
            except (APIConnectionError, APIResponseError) as fallback_error:
                print(f"❌ Резервный API также недоступен: {fallback_error}")
                
                # Используем кэш, если есть
                if cached_data:
                    print("💾 Использую кэшированные данные")
                    return cached_data
                
                # Если кэша нет - ошибка
                raise APIConnectionError("Все API недоступны и нет кэшированных данных")
    
    def is_using_fallback(self) -> bool:
        """Возвращает True если используется fallback API"""
        return self.use_fallback