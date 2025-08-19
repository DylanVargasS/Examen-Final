import json
import math
import pyodbc

class LectorJSON:
   
    def __init__(self, archivo_json):
        
        self.__archivo_path = archivo_json
        self._datos = self.__cargar_datos() 

    def __cargar_datos(self):
        
        try:
            with open(self.__archivo_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: El archivo '{self.__archivo_path}' no fue encontrado.")
            return None
        except json.JSONDecodeError:
            print(f"Error: El archivo '{self.__archivo_path}' no es un JSON válido.")
            return None

    def mostrar_toda_la_informacion(self):
        
        if self._datos and 'estudiantes' in self._datos:
            print("--- Información de todos los Estudiantes ---")
            for estudiante in self._datos['estudiantes']:
                print(f"Nombre: {estudiante['nombre']}, Apellido: {estudiante['apellido']}, Consecutivo: {estudiante['consecutivo']}")
            print("-------------------------------------------\n")
        else:
            print("No se encontraron datos de estudiantes para mostrar.")

    def _limpiar_texto(self, texto: str) -> str:
        
        
        reemplazos = {
            '0': 'O', '1': 'I', '3': 'E', '@': 'A', '#': ''
        }
        
        texto_limpio = texto.upper()
        for original, nuevo in reemplazos.items():
            texto_limpio = texto_limpio.replace(original, nuevo)
        
        
        return texto_limpio.strip()

    def filtrar_por_nombre(self, nombre_buscado: str):
        
        if not self._datos or 'estudiantes' not in self._datos:
            raise ValueError("No hay datos de estudiantes para filtrar.")

        nombre_buscado_limpio = nombre_buscado.upper()

        for estudiante in self._datos['estudiantes']:
            nombre_json = self._limpiar_texto(estudiante.get('nombre', ''))
            apellido_json = self._limpiar_texto(estudiante.get('apellido', ''))
            nombre_completo_json = f"{nombre_json} {apellido_json}"

            if nombre_completo_json == nombre_buscado_limpio:
                print(f"¡Registro encontrado para {nombre_buscado}!")
                
                return {
                    "bd": estudiante.get('bd'),
                    "consecutivo": estudiante.get('consecutivo')
                }
        
        
        raise ValueError(f"No se encontró el registro para el estudiante: {nombre_buscado}")

class Mision:
    
    def __init__(self, frase, misiones):
        self.__frase_original = frase
        self.__misiones = misiones
        self.__funciones_usadas = []

    def resolver_acertijo(self):
        
        frase_corregida = self.__frase_original
        print(f"Frase Original: '{frase_corregida}'")
        
        
        if 'Eliminar espacios al inicio' in self.__misiones[0]:
            frase_corregida = frase_corregida.lstrip()
            self.__funciones_usadas.append('lstrip()')
            print(f"Después Misión 1: '{frase_corregida}'")

        
        if 'Reemplazar guiones por espacios' in self.__misiones[1]:
            frase_corregida = frase_corregida.replace('-', ' ')
            self.__funciones_usadas.append("replace('-', ' ')")
            print(f"Después Misión 2: '{frase_corregida}'")
        
        
        if 'Eliminar caracteres especiales al final' in self.__misiones[2]:
            caracteres_a_eliminar = '.*#$&'
            frase_corregida = frase_corregida.rstrip(caracteres_a_eliminar)
            self.__funciones_usadas.append(f"rstrip('{caracteres_a_eliminar}')")
            print(f"Después Misión 3: '{frase_corregida}'")
        
        return frase_corregida, self.__funciones_usadas


def calcular_pk(n: int) -> int:
    
    
    pk = (n % 42) + 1
    return pk

def consultar_base_de_datos(pk: int):
    
    
    nombre_servidor = r'D005\SQLEXPRESS' 
    nombre_base_de_datos = 'ExamenFinal' 

    
    conn_str = (
        f'DRIVER={{ODBC Driver 17 for SQL Server}};'
        f'SERVER={nombre_servidor};'
        f'DATABASE={nombre_base_de_datos};'
        f'Trusted_Connection=yes;'
    )

    try:
        with pyodbc.connect(conn_str) as conn:
            cursor = conn.cursor()
            
            query = "SELECT mensaje, mision_1, mision_2, mision_3 FROM estudiante WHERE id = ?"
            cursor.execute(query, pk)
            registro = cursor.fetchone()
            if registro:
                return registro[0], [registro[1], registro[2], registro[3]]
            else:
                raise ValueError(f"No se encontró ningún registro en la base de datos con pk = {pk}")
    except pyodbc.Error as ex:
        sqlstate = ex.args[0]
        print(f"Error de conexión o consulta a la base de datos: {sqlstate}")
        print("Asegúrate de que el servidor SQL esté en ejecución y que el nombre del servidor sea correcto.")
        return None, None
    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}")
        return None, None


if __name__ == "__main__":
    MI_NOMBRE = "Dylan Josue Vargas Sibaja"
    
    try:
        
        lector = LectorJSON('archivo1.json')
        
        
        info_estudiante = lector.filtrar_por_nombre(MI_NOMBRE)
        consecutivo = info_estudiante['consecutivo']
        print(f"Consecutivo obtenido del JSON: {consecutivo}\n")

        
        llave_primaria = calcular_pk(consecutivo)
        print(f"Cálculo de la llave primaria (pk): ({consecutivo} mod 42) + 1 = {llave_primaria}\n")

        
        print(f"Consultando la base de datos por el registro con pk = {llave_primaria}...")
        frase_oculta, misiones = consultar_base_de_datos(llave_primaria)

        if frase_oculta and misiones:
            
            print("\n--- Resolviendo Acertijo ---")
            acertijo = Mision(frase_oculta, misiones)
            frase_final, funciones = acertijo.resolver_acertijo()
            
            print("\n================== RESULTADO FINAL ==================")
            
            print(f"Frase Corregida: {frase_final}")
            print(f"Funciones de cadena utilizadas: {funciones}")
            print("====================================================")

    except ValueError as ve:
        
        print(f"\nError de Valor: {ve}")