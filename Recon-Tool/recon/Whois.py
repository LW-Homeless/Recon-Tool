import socket
import re
from core.utils import obtain_domain

class Whois:
    """
    Consulta y retorna el registro WHOIS de un dominio.

    Extrae el dominio de la URL proporcionanda determina el servidor
    WHOIS correspondiente consultando whois.iana.org, y obtiene el
    registro WHOIS completo mediante una conexion TCP directa al puerto 43

    Atributos:
        __dominio (str): Dominio extraído de la URL (ej. 'ejemplo.com')
        __response (bytes): Respuesta cruda recibida del servidor WHOIS.
    """

    def __init__(self, url):
        """
        Inicializa la instancia extrayendo el dominio de la URL.

        Args:
            url(str): URL completa de la que se desea consultar el
                      registro WHOIS (ej. 'https://www.ejemplo.com')
        """

        self.__domain = obtain_domain(url)
        self.__response = ''

    def server_connection(self, domain):
        """
        Establece una conexión TCP con un servidor WHOIS y retorna una respuesta.

        Abre un socket al puerto 43 del servidor indicado, envía el dominio
        almacenado en la instancia y lee la respuesta completa en bloques de
        de 4096 bytes. El timeout de la conexión está fijado en 10 segundo.

        Args:
            domain(str): Hostname del servidor WHOIS a consultar (ej. 'whois.iana.org')

        Returns:
            str: Respuesta completa del servidor WHOIS decodificada en en UTF-8.
                 Los caracteres no decodificables son reemplazados. En caso
                 de error, retorna un mensaje descriptivo.

        Raises:
            No lanza excepciones; los errores son manejados internamente.
        """
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(10)
                s.connect((domain, 43))
                s.sendall(f"{self.__domain}\r\n".encode())

                self.__response = b""

                while True:
                    data = s.recv(4096)

                    if not data:
                        break

                    self.__response += data

            return self.__response.decode(errors='replace')

        except socket.timeout:
            return 'Connection timeout.'

        except Exception:
            return 'Something went wrong; Whois records could not be obtained.'

    def whois_query(self):
        """
        Ejecuta una consulta WHOIS completa para el dominio de la instancia.

        Realiza dos conexiones secuenciales: primero consulta whois.iana.org
        para obtener el servidor WHOIS autoritativo del TLD, y luego consulta
        ese servidor para obtener el registro WHOIS completo del dominio.

        Returns:
            str: Registro WHOIS completo del dominio retornado por el servidor
                 autoritativo.

        Raises:
            AttributeError: Si la respuesta de whois.iana.org no contiene un
                            campo 'refer', lo que impide determinar el servidor
                            autoritativo.
        """
        try:
            tld_server = self.server_connection('whois.iana.org')
            match = re.search(r"refer:\s+(\S+)", tld_server, re.IGNORECASE).group(1)

            if match == '':
                raise AttributeError
            else:
                whois = self.server_connection(match)

            return whois
        except AttributeError:
            return "WHOIS field 'refer' could not be obtained."
        except Exception:
            return 'Something is wrong; The WHOIS records could not be obtained.'
