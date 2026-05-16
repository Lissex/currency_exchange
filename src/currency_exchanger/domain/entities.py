from dataclasses import dataclass, field
from datetime import datetime
from .value_objects import CurrencyCode, ExchangeRate

@dataclass(frozen=True)
class Currency:
    code: CurrencyCode
    name: str
    nominal: int = 1
    
    def __post_init__(self):
        if not self.code or len(self.code) != 3:
            raise ValueError(f"Invalid currency code: {self.code}")

@dataclass
class CurrencySnapshot:
    date: datetime
    currencies: dict[CurrencyCode, Currency]
    rates: dict[tuple[CurrencyCode, CurrencyCode], ExchangeRate]
    
    def get_rate(self, from_currency: CurrencyCode, to_currency: CurrencyCode) -> ExchangeRate | None:
        return self.rates.get((from_currency, to_currency))