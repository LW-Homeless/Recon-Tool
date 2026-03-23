from wappalyzer import analyze


class DetectTechnologies:
    """
    Detecta y retorna las tecnologías utilizadas por un sitio web.

    Utiliza la librería Wappalyzer para analizar la URL proporcionada
    e identificar frameworks, CMS, servidores, librerías y otras
    tecnologías presentes en el sitio.

    Attributes:
        __url (str): URL del sitio web a analizar.
        __dict_technologies (dict): Diccionario acumulativo con las
                                    tecnologías detectadas.
    """
    def __init__(self, url):
        """
        Inicializa la instancia con la URL del sitio a analizar.

        Args:
            url (str): URL completa del sitio web a analizar
                       (ej. 'https://www.ejemplo.com').
        """
        self.__url = url
        self.__dict_technologies = {}

    def get_technologies(self):
        """
        Analiza el sitio web y retorna las tecnologías detectadas.

        Realiza un escaneo de tipo 'balanced' sobre la URL de la instancia,
        equilibrando velocidad y profundidad de detección. Por cada tecnología
        encontrada extrae su versión y su categoría principal.

        Returns:
            dict: Diccionario donde cada clave es el nombre de una tecnología
                  y su valor es un diccionario con:

                  - 'version' (str | None): Versión detectada de la tecnología,
                    o None si no fue posible determinarla.

                  - 'category' (str | None): Categoría principal de la tecnología
                    (ej. 'CMS', 'Web servers', 'JavaScript libraries'),
                    o None si no tiene categoría asignada.

            str: 'No technologies were detected' si ocurre cualquier
                 error durante el análisis.

        Raises:
            No lanza excepciones; los errores son manejados internamente.

        Notes:
            - El modo 'balanced' equilibra velocidad y precisión; otros modos
              disponibles en Wappalyzer son 'fast' y 'thorough'.
        """
        try:
            results = analyze(self.__url, scan_type='balanced')

            for web in results.values():
                for key, value in web.items():
                    self.__dict_technologies[key] = {
                        'version': value.get('version'),
                        'category': value.get('categories', [None])[0]
                    }

            return self.__dict_technologies

        except Exception:
            return 'No technologies were detected'
