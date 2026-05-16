import json
import csv
from pathlib import Path
from datetime import datetime
from ..application.dto import CurrencySnapshotDTO

class FileExporter:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def export_to_json(self, snapshot: CurrencySnapshotDTO, filename: str | None = None):
        if filename is None:
            filename = f"rates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = self.output_dir / filename
        
        # Конвертируем DTO в dict
        data = {
            "timestamp": datetime.now().isoformat(),
            "date": snapshot.date,
            "rates": [
                {
                    "currency_code": rate.currency_code,
                    "currency_name": rate.currency_name,
                    "rate_to_rub": float(rate.rate_to_rub),
                    "change": float(rate.change) if rate.change else None,
                    "change_percent": float(rate.change_percent) if rate.change_percent else None
                }
                for rate in snapshot.rates
            ],
            "conversions": [
                {
                    "from": conv.from_currency,
                    "to": conv.to_currency,
                    "amount": float(conv.amount),
                    "converted": float(conv.converted_amount)
                }
                for conv in snapshot.conversions
            ]
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def export_to_csv(self, snapshot: CurrencySnapshotDTO, filename: str | None = None):
        if filename is None:
            filename = f"rates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        filepath = self.output_dir / filename
        
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Валюта", "Название", "Курс к RUB", "Изменение (RUB)", "Изменение (%)"])
            
            for rate in snapshot.rates:
                writer.writerow([
                    rate.currency_code,
                    rate.currency_name,
                    f"{rate.rate_to_rub:.4f}",
                    f"{rate.change:+.4f}" if rate.change else "N/A",
                    f"{rate.change_percent:+.2f}%" if rate.change_percent else "N/A"
                ])
            
            writer.writerow([])
            writer.writerow(["КОНВЕРТАЦИИ"])
            writer.writerow(["Из", "В", "Сумма", "Результат"])
            
            for conv in snapshot.conversions:
                writer.writerow([
                    conv.from_currency,
                    conv.to_currency,
                    f"{conv.amount}",
                    f"{conv.converted_amount:.2f}"
                ])
        
        return filepath