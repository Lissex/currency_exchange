from datetime import datetime
from decimal import Decimal
from ..domain.entities import Currency, CurrencySnapshot
from ..domain.value_objects import CurrencyCode, ExchangeRate
from ..domain.repositories import CurrencyRepository
from .api_client import ResilientAPIClient
from .exceptions import APIResponseError

class CBRCurrencyRepository(CurrencyRepository):
    def __init__(self, api_client: ResilientAPIClient):
        self.api_client = api_client
    
    async def get_latest_snapshot(self) -> CurrencySnapshot:
        raw_data = self.api_client.fetch_rates()
        
        currencies = {}
        rates = {}
        
        # Создаем валюты
        for code, rate_data in raw_data["rates"].items():
            currency_code = CurrencyCode(code)
            currencies[currency_code] = Currency(
                code=currency_code,
                name=rate_data["name"],
                nominal=rate_data.get("nominal", 1)
            )
            
            # Создаем курс к базовой валюте
            if raw_data["base_currency"] == "RUB":
                exchange_rate = ExchangeRate(
                    from_currency=currency_code,
                    to_currency=CurrencyCode("RUB"),
                    rate=rate_data["rate"] / rate_data.get("nominal", 1),
                    previous_rate=rate_data.get("previous_rate") / rate_data.get("nominal", 1) 
                        if rate_data.get("previous_rate") else None
                )
            else:
                # Для fallback API, где базовая валюта может быть другой
                exchange_rate = ExchangeRate(
                    from_currency=currency_code,
                    to_currency=CurrencyCode(raw_data["base_currency"]),
                    rate=rate_data["rate"],
                    previous_rate=None
                )
            
            rates[(currency_code, CurrencyCode("RUB"))] = exchange_rate
        
        # Добавляем базовую валюту
        base_code = CurrencyCode(raw_data["base_currency"])
        if base_code not in currencies:
            currencies[base_code] = Currency(
                code=base_code,
                name="Базовая валюта",
                nominal=1
            )
        
        return CurrencySnapshot(
            date=raw_data["date"],
            currencies=currencies,
            rates=rates
        )
    
    async def get_snapshot_by_date(self, date: str) -> CurrencySnapshot | None:
        # Для простоты возвращаем только текущие данные
        if date == datetime.now().strftime("%Y-%m-%d"):
            return await self.get_latest_snapshot()
        return None