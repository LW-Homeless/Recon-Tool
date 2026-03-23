from core.utils import obtain_domain

import dns.resolver


class DNS:
    """
    Consulta y retorna los registros de DNS de un dominio.

    Extrae el dominio de la URL proporcionada y realiza consulta para
    los tipos de registros DNS más comunes, retornando los resultados
    en un diccionario.

    Atributos:
        __url (str): URL completa proporcionada al instanciar la clase.
        __dominio (str): Dominio extraído de la URL (ej. 'ejemplo.com').
    """

    def __init__(self, url):
        """
        Inicializa la instancia con la URL objetivo.

        Args:
             url (str): URL completa del sitio a consultar (ej. 'https://www.ejemplo.com')
        """
        self.__url = url
        self.__dominio = ''

    def get_dns_records(self):
        """
        Consulta los registros DNS del dominio y los retorna como diccionario.

        Realiza consultas para los siguientes tipos de registros:
        A, AAAA, MX, TXT, NS, CNAME, SOA y PTR. Cada tipo se consulta de forma independiente,
        por lo que el fallo en uno no interrumpe los demás. Si el dominio no existe, retorna un diccionario con
        una única clave 'Error'.

        Returns:
             dict: Diccionario donde cada clave es tipo de registro DNS
             y su valor es un string con los resultados separados por salto de línea.
             Los valores posibles por registros son:

             - Resultado(s) de la consulta si existen registros.
             - 'No DNS records' si el tipo no tiene registros.
             - 'DNS record timeout' si la consulta execede el tiempo.
             - {'Error': 'Domain does not exist'} si el dominio no existe.

        Raises:
            No lanza excepciones; todos los errores son manejados internamente.
        """
        self.__dominio = obtain_domain(self.__url)

        registers = ['A', 'AAAA', 'MX', 'TXT', 'NS', 'CNAME', 'SOA', 'PTR']

        dict_register = {}

        for register in registers:
            try:
                dict_register[register] = '\n'.join([str(r) for r in dns.resolver.resolve(self.__dominio, register)])

            except dns.resolver.NoAnswer:
                dict_register[register] = 'No DNS records'
                continue
            except dns.resolver.Timeout:
                dict_register[register] = 'DNS record timeout'
                continue
            except dns.resolver.NXDOMAIN:
                dict_register["Error"] = 'Domain does not exist'
                break
            except dns.resolver.DNSException:
                dict_register[register] = 'DNS record error'
                continue

        return dict_register
