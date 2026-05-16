from abc import ABC, abstractmethod
from .entities import CurrencySnapshot

class CurrencyRepository(ABC):
    @abstractmethod
    async def get_latest_snapshot(self) -> CurrencySnapshot:
        """Get latest currency rates snapshot"""
        pass
    
    @abstractmethod
    async def get_snapshot_by_date(self, date: str) -> CurrencySnapshot | None:
        """Get snapshot by date (YYYY-MM-DD)"""
        pass