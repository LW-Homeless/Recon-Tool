import random
from urllib.parse import urlparse

import tldextract


def obtain_domain(url):
    """
    Extrae el dominio principal de una URL.

    Utiliza tldextract para separar el dominio y el sufijo de la URL, ignorando subdominios y ruta.

    Args:
        url: URL completa de la que se desea extraer el dominio (ej. https://www.ejemplo.com).

    Returns:
        str: Dominio principal con su TLD (ej. ejemplo.com)
    """
    domain = tldextract.extract(url)
    return f"{domain.domain}.{domain.suffix}"


def validate_url(url):
    """
    Valida si una URL tiene formato correcto.
    Comprueba que la URL contenga un esquema válido('http' o 'https')
    y un dominio (nectloc). No verifica si la URL es accesible en red,
    solo si su estructura es válida.

    Args:
        URL (str): URL a validar (ej. 'https://www.ejemplo.com').

    Returns:
        bool: True si la URL es válida, False si el esquema o el dominio no son válidos.

        str: Mensaje de error si ocurre una excepción inesperada durante el análisis.

    Raises:
        No lanza excepciones; los errores son manejados internamente.

    Notas:
        - Esquemas como 'ftp://' o 'ws://' serán considerados invalidos.
        - Una URL sin esquema como 'www.ejemplo.com' tambien retornará False.
    """
    try:
        parsed = urlparse(url)

        if parsed.scheme not in ['http', 'https'] or not parsed.netloc:
            return False
        else:
            return True
    except Exception:
        return 'The URL could not be validated.'
