from decimal import Decimal
from typing import Optional
from ..domain.repositories import CurrencyRepository
from ..domain.value_objects import CurrencyCode, Money
from .dto import CurrencyRateDTO, ConversionDTO, CurrencySnapshotDTO

class CurrencyService:
    def __init__(self, repository: CurrencyRepository):
        self.repository = repository
    
    async def get_current_rates(
        self, 
        target_currencies: list[str] | None = None
    ) -> CurrencySnapshotDTO:
        snapshot = await self.repository.get_latest_snapshot()
        
        if target_currencies:
            target_codes = [CurrencyCode(code) for code in target_currencies]
        else:
            target_codes = [code for code in snapshot.currencies.keys() if code != "RUB"]
        
        rates = []
        for currency_code in target_codes:
            if currency_code not in snapshot.currencies:
                continue
                
            rate = snapshot.get_rate(currency_code, CurrencyCode("RUB"))
            if rate:
                currency = snapshot.currencies[currency_code]
                rates.append(CurrencyRateDTO(
                    currency_code=currency_code,
                    currency_name=currency.name,
                    rate_to_rub=rate.rate,
                    change=rate.change,
                    change_percent=rate.change_percent
                ))
        
        rates.sort(key=lambda x: x.rate_to_rub, reverse=True)
        
        # Базовые конвертации
        conversions = []
        popular_amounts = [(Decimal("100"), "USD"), (Decimal("100"), "EUR")]
        
        for amount, code in popular_amounts:
            rate = snapshot.get_rate(CurrencyCode(code), CurrencyCode("RUB"))
            if rate:
                money = Money(amount, CurrencyCode(code))
                converted = rate.convert(money)
                conversions.append(ConversionDTO(
                    from_currency=CurrencyCode(code),
                    to_currency=CurrencyCode("RUB"),
                    amount=amount,
                    converted_amount=converted.amount
                ))
        
        return CurrencySnapshotDTO(
            date=snapshot.date.strftime("%Y-%m-%d %H:%M:%S"),
            rates=rates,
            conversions=conversions
        )
    
    async def get_specific_currency_rate(
        self, 
        currency_code: str
    ) -> Optional[CurrencyRateDTO]:
        """Получение курса для конкретной валюты"""
        snapshot = await self.repository.get_latest_snapshot()
        code = CurrencyCode(currency_code.upper())
        
        if code not in snapshot.currencies:
            return None
        
        rate = snapshot.get_rate(code, CurrencyCode("RUB"))
        if not rate:
            return None
        
        currency = snapshot.currencies[code]
        return CurrencyRateDTO(
            currency_code=code,
            currency_name=currency.name,
            rate_to_rub=rate.rate,
            change=rate.change,
            change_percent=rate.change_percent
        )
    
    async def convert_amount(
        self, 
        from_currency: str, 
        to_currency: str, 
        amount: Decimal
    ) -> Optional[Money]:
        """Конвертация произвольной суммы между любыми валютами"""
        snapshot = await self.repository.get_latest_snapshot()
        from_code = CurrencyCode(from_currency.upper())
        to_code = CurrencyCode(to_currency.upper())
        
        # Конвертируем в RUB сначала если нужно
        if from_code != CurrencyCode("RUB"):
            rate_to_rub = snapshot.get_rate(from_code, CurrencyCode("RUB"))
            if not rate_to_rub:
                return None
            money_in_rub = rate_to_rub.convert(Money(amount, from_code))
        else:
            money_in_rub = Money(amount, CurrencyCode("RUB"))
        
        # Конвертируем из RUB в целевую валюту
        if to_code != CurrencyCode("RUB"):
            # Нам нужен обратный курс RUB -> to_code
            # Находим курс to_code -> RUB и считаем обратный
            rate_from_rub = snapshot.get_rate(to_code, CurrencyCode("RUB"))
            if not rate_from_rub:
                return None
            # Обратная конвертация
            result_amount = money_in_rub.amount / rate_from_rub.rate
            return Money(result_amount, to_code)
        
        return money_in_rub