import os
import sys
import time

from core.utils import validate_url
from recon.Whois import Whois
from recon.hearders import Headers
from recon.DetectTechnologies import DetectTechnologies
from recon.DNS import DNS

from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.align import Align
from rich import box
from rich.prompt import Prompt
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, MofNCompleteColumn
from rich.live import Live
from rich.console import Group
import socket


class Main:
    """
    Ejecuta el flujo principal de la aplicación.

        Limpia la pantalla, muestra el banner, solicita una URL al usuario
        y ejecuta secuencialmente los módulos de reconocimiento: Headers,
        DetectTechnologies, DNS y Whois. Los resultados se muestran en
        paneles a medida que cada módulo finaliza, con una barra de progreso
        que permanece al fondo de la pantalla.

        Raises:
            SystemExit: Si el usuario ingresa 'q' o se interrumpe el proceso
                        con Ctrl+C.

        Notes:
            - La barra de progreso usa Rich Live + Group para renderizar
              paneles y progreso simultáneamente sin mezclarlos visualmente.

            - Si el usuario presiona Ctrl+C en cualquier momento, la aplicación
              limpia la pantalla y termina de forma ordenada.
    """
    @staticmethod
    def main():
        Main.clean_screen()

        console = Console()

        title = Text()
        title.append("Recon Tool", style="bold green")
        title.append("·v1.0")

        subtitle = Text("Created by: Homeless", style="italic dim")

        console.print(
            Panel(
                Align.center(title + "\n" + subtitle),
                border_style="cyan",
                padding=(1, 6),
                box=box.ROUNDED,
                width=100
            )
        )

        console.print()

        try:
            user_input = Prompt.ask("[bold cyan]›[/] [bold white]Enter a URL[/] [dim](o 'q' para salir)[/]").strip()

            if validate_url(user_input) == False:
                console.print("[bold cyan]›[/] [bold red]Invalid URL. Please enter a complete URL (Ex: https://www.ejemplo.com or https://ejemplo.com).[/]")
                sys.exit(1)

            if user_input == "q":
                console.print("\n[dim]Hasta luego[/]\n")
                sys.exit(0)

            if Main.has_internet_connection() == False:
                console.print("[bold cyan]›[/] [bold red]There is no internet connection[/]")
            else:
                console.print()

                progress = Progress(
                    SpinnerColumn(),
                    TextColumn("[bold cyan]{task.description}"),
                    BarColumn(),
                    MofNCompleteColumn(),
                )

                task = progress.add_task("Analizando...", total=4)
                output = []

                def render():
                    """
                    Reconstruye el grupo de renderizado con los paneles
                    acumulados y la barra de progreso al fondo.

                    Returns:
                        Group: Objeto Rich con todos los paneles completados
                               más la barra de progreso activa.
                    """
                    return Group(*output, progress)  # ← se reconstruye en cada llamada

                with Live(render(), console=console, refresh_per_second=10) as live:

                    # Headers
                    progress.update(task, description="Retrieving HTTP Headers...")
                    header_results = Headers(user_input).get_headers()
                    progress.advance(task)
                    output.append(Main.panel_result_dict(header_results,
                                                         title="Headers HTTP",
                                                         name_cols=["Header", "Value"]))
                    live.update(render())

                    # Tecnologías
                    progress.update(task, description="Detecting Technologies...")
                    technology_results = DetectTechnologies(user_input).get_technologies()
                    progress.advance(task)
                    output.append(Main.panel_result_dict(technology_results,
                                                         title="Web Technologies",
                                                         name_cols=["Technology", "Version", "Description"]))
                    live.update(render())

                    # DNS
                    progress.update(task, description="Querying DNS...")
                    dns_results = DNS(user_input).get_dns_records()
                    progress.advance(task)
                    output.append(Main.panel_result_dict(dns_results,
                                                         title="DNS Records",
                                                         name_cols=['Record', 'Value']))
                    live.update(render())

                    # WHOIS
                    progress.update(task, description="Checking WHOIS...")
                    whois_result = Whois(user_input).whois_query()
                    progress.advance(task)
                    output.append(Main.panel_result_text(whois_result))
                    live.update(render())

                    progress.update(task, description="[bold green]Analysis complete!")

        except KeyboardInterrupt:
            console.print("\n[dim]Saliendo...[/]\n")
            time.sleep(3)
            Main.clean_screen()
            sys.exit(0)

    @staticmethod
    def panel_result_dict(result_dict, title, name_cols):
        """
        Construye una tabla Rich a partir de un diccionario de resultados.

        Genera una tabla con columnas dinámicas según `name_cols`. Si el
        valor de una clave es un diccionario anidado, sus valores se
        distribuyen en columnas adicionales. Si es un valor simple, se
        coloca en la segunda columna.

        Args:
            result_dict (dict): Diccionario con los datos a mostrar.
                                Los valores pueden ser simples o diccionarios
                                anidados (ej. los retornados por DetectTechnologies).
            title (str): Título que se muestra sobre la tabla.
            name_cols (list): Lista con los nombres de las columnas
                              (ej. ['Header', 'Value'] o
                              ['Technology', 'Version', 'Description']).

        Returns:
            Table: Tabla Rich lista para ser impresa o añadida a un Group.
        """
        table = Table(title=title, title_justify="left", show_lines=True, box=box.ROUNDED, expand=False, width=100)

        for col in range(len(name_cols)):
            table.add_column(name_cols[col], style="cyan")

        for key, value in result_dict.items():
            if isinstance(value, dict):
                row = [key] + [str(v) for v in value.values()]
            else:
                row = [key, str(value)]

            table.add_row(*row)

        return table

    @staticmethod
    def panel_result_text(result_text):
        """
        Construye un panel Rich para mostrar texto plano con formato.

        Envuelve el texto en un Panel con borde redondeado y estilo
        cyan, con padding horizontal para mejorar la legibilidad.
        Usado principalmente para mostrar el resultado de WHOIS.

        Args:
            result_text (str): Texto a mostrar dentro del panel.

        Returns:
            Panel: Panel Rich listo para ser impreso o añadido a un Group.
        """
        result = Text(justify="left")
        result.append(result_text)

        panel = Panel(result,
                      title="Whois Results",
                      title_align="left",
                      border_style="cyan",
                      padding=(1, 6),
                      box=box.ROUNDED,
                      width=100
                      )
        return panel

    @staticmethod
    def clean_screen():
        """
        Limpia la pantalla de la terminal según el sistema operativo.

        Ejecuta 'clear' en sistemas Unix/Linux y 'cls' en Windows.

        Notes:
            - Detecta el sistema operativo mediante `os.name`.
            - Cubre los valores 'posix' (Unix), 'nt', 'ce' y 'dos' (Windows).
        """
        if os.name == "posix":
            os.system("clear")
        elif os.name == "ce" or os.name == "dos" or os.name == "nt":
            os.system("cls")

    @staticmethod
    def has_internet_connection():
        """Comprueba si hay acceso a internet intentando conectar a Google DNS."""
        try:
            socket.setdefaulttimeout(3)
            socket.create_connection(("8.8.8.8", 53))
            return True
        except OSError:
            return False


if __name__ == "__main__":
    Main.main()
