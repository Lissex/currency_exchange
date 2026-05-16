from dataclasses import dataclass
from decimal import Decimal
from typing import NewType

CurrencyCode = NewType('CurrencyCode', str)

@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency_code: CurrencyCode
    
    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Amount cannot be negative")
    
    def __add__(self, other: 'Money') -> 'Money':
        if self.currency_code != other.currency_code:
            raise ValueError(f"Cannot add different currencies: {self.currency_code} != {other.currency_code}")
        return Money(self.amount + other.amount, self.currency_code)
    
    def __mul__(self, multiplier: Decimal) -> 'Money':
        return Money(self.amount * multiplier, self.currency_code)
    
    def round(self, places: int = 2) -> 'Money':
        return Money(round(self.amount, places), self.currency_code)

@dataclass(frozen=True)
class ExchangeRate:
    from_currency: CurrencyCode
    to_currency: CurrencyCode
    rate: Decimal
    previous_rate: Decimal | None = None
    
    @property
    def change(self) -> Decimal | None:
        if self.previous_rate is None:
            return None
        return self.rate - self.previous_rate
    
    @property
    def change_percent(self) -> Decimal | None:
        if self.previous_rate is None or self.previous_rate == 0:
            return None
        return ((self.rate - self.previous_rate) / self.previous_rate) * 100
    
    def convert(self, amount: Money) -> Money:
        if amount.currency_code != self.from_currency:
            raise ValueError(f"Currency mismatch: {amount.currency_code} != {self.from_currency}")
        converted = amount * self.rate
        return Money(converted.amount, self.to_currency)