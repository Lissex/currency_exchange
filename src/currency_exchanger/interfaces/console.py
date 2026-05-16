from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text
from rich import box
from rich.layout import Layout
from rich.live import Live
from rich.progress import Progress, SpinnerColumn, TextColumn
import sys
from ..application.dto import CurrencySnapshotDTO, CurrencyRateDTO

class ConsoleRenderer:
    def __init__(self):
        self.console = Console()
    
    def render_rates(self, snapshot: CurrencySnapshotDTO, is_fallback: bool = False):
        """Красивый вывод курсов валют"""
        self.console.clear()
        
        # Статус API
        status_text = ""
        if is_fallback:
            status_text = "\n[bold yellow]⚠️  РЕЖИМ РЕЗЕРВНОГО API (данные могут отличаться от официальных)[/bold yellow]\n"
        
        # Заголовок
        title = Panel(
            f"[bold cyan]💱 КУРСЫ ВАЛЮТ[/bold cyan]\n"
            f"[dim]Актуально на {snapshot.date}[/dim]{status_text}",
            box=box.ROUNDED,
            style="cyan"
        )
        self.console.print(title)
        
        # Таблица с курсами
        table = Table(
            title="📊 Основные котировки",
            title_style="bold yellow",
            box=box.SIMPLE,
            show_header=True,
            header_style="bold white"
        )
        
        table.add_column("Валюта", style="cyan", no_wrap=True)
        table.add_column("Курс к RUB", justify="right", style="green")
        table.add_column("Изменение", justify="right")
        table.add_column("Динамика", justify="center")
        
        for rate in snapshot.rates:
            if rate.change is not None and rate.change != 0:
                change_text = f"{rate.change:+.4f} ₽"
                if rate.change > 0:
                    change_style = "red"
                    emoji = "📈"
                elif rate.change < 0:
                    change_style = "green"
                    emoji = "📉"
                else:
                    change_style = "yellow"
                    emoji = "➡️"
                
                change_display = Text(f"{change_text} ({rate.change_percent:+.2f}%)", style=change_style)
            else:
                change_display = Text("Нет данных", style="dim")
                emoji = "❓"
            
            table.add_row(
                f"{emoji} {rate.currency_code} - {rate.currency_name[:20]}",
                f"{rate.rate_to_rub:.4f} ₽",
                change_display,
                emoji
            )
        
        self.console.print(table)
        
        # Конвертации
        if snapshot.conversions:
            conv_panel = Panel(
                self._format_conversions(snapshot.conversions),
                title="💰 Популярные конвертации",
                title_align="left",
                border_style="bright_blue",
                box=box.ROUNDED
            )
            self.console.print(conv_panel)
    
    def render_single_currency(self, rate: CurrencyRateDTO):
        """Вывод курса одной валюты"""
        panel_content = f"""
[bold cyan]💵 {rate.currency_code} - {rate.currency_name}[/bold cyan]

[bold]Курс к RUB:[/bold] [green]{rate.rate_to_rub:.4f} ₽[/green]

"""
        if rate.change and rate.change_percent:
            change_color = "red" if rate.change > 0 else "green" if rate.change < 0 else "yellow"
            panel_content += f"""[bold]Изменение:[/bold] [{change_color}]{rate.change:+.4f} ₽ ({rate.change_percent:+.2f}%)[/{change_color}]
"""
        
        panel = Panel(
            panel_content,
            title="🔍 КУРС ВАЛЮТЫ",
            border_style="green",
            box=box.ROUNDED
        )
        self.console.print(panel)
    
    def render_conversion_result(self, from_currency: str, to_currency: str, amount: float, result: float):
        """Вывод результата конвертации"""
        result_panel = Panel(
            f"[bold yellow]{amount} {from_currency}[/bold yellow] = "
            f"[bold green]{result:.2f} {to_currency}[/bold green]",
            title="🔄 РЕЗУЛЬТАТ КОНВЕРТАЦИИ",
            border_style="bright_green",
            box=box.HEAVY
        )
        self.console.print(result_panel)
    
    def render_help(self):
        """Вывод справки по командам"""
        help_text = """
[bold cyan]📚 ДОСТУПНЫЕ КОМАНДЫ:[/bold cyan]

[green]• list[/green] или [green]l[/green]     - Показать все курсы валют
[green]• show USD[/green] или [green]s USD[/green] - Показать курс конкретной валюты
[green]• convert 100 USD EUR[/green] или [green]c 100 USD EUR[/green] - Конвертировать валюту
[green]• help[/green] или [green]h[/green]     - Показать эту справку
[green]• exit[/green] или [green]q[/green]      - Выйти из программы

[dim]Примеры:[/dim]
  > show BTC
  > convert 50 EUR USD
  > convert 1000 RUB USD
"""
        self.console.print(Panel(help_text, title="ℹ️ СПРАВКА", border_style="cyan"))
    
    def render_error(self, error_message: str):
        error_panel = Panel(
            f"[bold red]❌ ОШИБКА[/bold red]\n\n{error_message}",
            box=box.ROUNDED,
            style="red"
        )
        self.console.print(error_panel)
    
    def _format_conversions(self, conversions) -> str:
        lines = []
        for conv in conversions:
            lines.append(
                f"  • [bold yellow]{conv.amount} {conv.from_currency}[/bold yellow] = "
                f"[bold green]{conv.converted_amount:.2f} {conv.to_currency}[/bold green]"
            )
        return "\n".join(lines)
    
    def prompt_command(self) -> str:
        """Запрос команды у пользователя"""
        return Prompt.ask("\n[bold cyan]💡 Введите команду[/bold cyan] (help для справки)")