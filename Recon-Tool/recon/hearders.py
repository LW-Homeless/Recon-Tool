import requests

class Headers:
    """
    Obtiene y expone las headers HTTP de una URL dada.

    Realiza una petición GET a la URL proporcionada usando un Usert-Agent personalizado
    y retorna los headers de la respuesta como diccionario.

    Atributos:
        __url: URL objetivo de la petición.
        __response: Respuesta HTTP obtenida.
        __headers: Headers extraído de la respuesta.
    """

    def __init__(self, url):
        """
        Inicializa la instancia con la URL objetivo.

        Args:
            Url completa a consultar, incluye esquema (ej. 'https://www.ejemplo.com').
        """
        self.__url = url
        self.__response = ''
        self.__headers = ''

    def get_headers(self):
        """
        Realiza una petición GET y retorna los headers HTTP de la respuesta.

        Usa un User-Agent personalizado en la petición para reducir
        la probabilidad de ser bloqueado por el servidor. El timeout
        de la conexión está fijado en 10 segundos.

        Returns:
            dict: Headers HTTP de la respuesta si la petición es exitosa.
            str: Mensaje de error descriptivo si ocurre alguna excepción.

        Raises:
            No lanza excepciones; todos los son manejado internamente.
        """
        try:

            self.__response = requests.get(
                self.__url,
                headers={'User-Agent':'Mozilla/5.0 (compatible; MSIE 10.0; Windows NT 6.1; WOW64; Trident/6.0)'},
                timeout=10
            )

            self.__headers = self.__response.headers
            return dict(self.__headers)

        except requests.exceptions.MissingSchema:
            return 'Invalid URL, please check if the URL is valid.'
        except requests.exceptions.ConnectionError:
            return 'Connection error, please check if the URL is valid.'
        except requests.exceptions.Timeout:
            return 'Connection timeout.'
        except Exception:
            return 'Something went wrong; HTTP headers could not be obtained.'
