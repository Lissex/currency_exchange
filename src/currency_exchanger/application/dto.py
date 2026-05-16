from dataclasses import dataclass
from decimal import Decimal
from ..domain.value_objects import CurrencyCode

@dataclass
class CurrencyRateDTO:
    currency_code: CurrencyCode
    currency_name: str
    rate_to_rub: Decimal
    change: Decimal | None
    change_percent: Decimal | None

@dataclass
class ConversionDTO:
    from_currency: CurrencyCode
    to_currency: CurrencyCode
    amount: Decimal
    converted_amount: Decimal

@dataclass
class CurrencySnapshotDTO:
    date: str
    rates: list[CurrencyRateDTO]
    conversions: list[ConversionDTO]