import multiprocessing as mp
from multiprocessing import Manager
import math
import time
import hashlib
from multiprocessing.managers import BaseManager

# ======================================================
# CACHÉ LRU COMPARTIDA ENTRE PROCESOS
# ======================================================
class CacheLRU:
    def __init__(self, capacidad=10):
        self.capacidad = capacidad
        self.datos = {}
    
    def obtener(self, clave):
        if clave in self.datos:
            valor, _ = self.datos[clave]
            self.datos[clave] = (valor, time.time())
            return valor
        return None

    def guardar(self, clave, valor):
        if clave in self.datos:
            self.datos[clave] = (valor, time.time())
            return
        
        if len(self.datos) >= self.capacidad:
            clave_vieja = min(self.datos, key=lambda k: self.datos[k][1])
            del self.datos[clave_vieja]

        self.datos[clave] = (valor, time.time())

BaseManager.register('CacheLRU', CacheLRU)#todos con el mismo cache

# ======================================================
# CLAVE ÚNICA PARA CACHÉ
# ======================================================
def crear_clave(nombre, datos):
    h = hashlib.sha256(str(datos).encode()).hexdigest()
    return f"{nombre}:{h}"

# ======================================================
# OPERACIONES ESTADÍSTICAS BÁSICAS
# ======================================================
def suma(datos):
    return sum(datos)

def media(datos, suma_cache=None):
    if suma_cache is not None:
        return suma_cache / len(datos)
    return sum(datos) / len(datos)

def mediana(datos):
    datos_ordenados = sorted(datos)
    n = len(datos)
    mitad = n // 2
    if n % 2 == 0:
        return (datos_ordenados[mitad - 1] + datos_ordenados[mitad]) / 2
    return datos_ordenados[mitad]

def moda(datos):
    conteo = {}
    for d in datos:
        conteo[d] = conteo.get(d, 0) + 1
    max_f = max(conteo.values())
    modas = [k for k, v in conteo.items() if v == max_f]
    return modas if len(modas) > 1 else modas[0]

def varianza(datos, media_cache=None):
    if media_cache is None:
        media_cache = media(datos)
    return sum((x - media_cache) ** 2 for x in datos) / len(datos)

def desviacion(datos, varianza_cache=None):
    if varianza_cache is None:
        varianza_cache = varianza(datos)
    return math.sqrt(varianza_cache)

def maximo(datos):
    return max(datos)

def minimo(datos):
    return min(datos)

# ======================================================
# OPERACIONES ESTADÍSTICAS AVANZADAS
# ======================================================
def percentil(datos, p, datos_ordenados=None):
    if datos_ordenados is None:
        datos_ordenados = sorted(datos)
    k = (len(datos) - 1) * (p / 100)
    f = math.floor(k) #redondeo hacia abajo
    c = math.ceil(k) #redondeo hacia arriba
    if f == c:
        return datos_ordenados[int(k)]
    return datos_ordenados[int(f)] * (c - k) + datos_ordenados[int(c)] * (k - f)

def coef_variacion(datos, media_cache=None, desviacion_cache=None):
    if media_cache is None:
        media_cache = media(datos)
    if desviacion_cache is None:
        desviacion_cache = desviacion(datos, None)
    return (desviacion_cache / media_cache) * 100 if media_cache != 0 else 0

def rango_intercuartilico(datos, q1_cache=None, q3_cache=None, datos_ordenados=None):
    if datos_ordenados is None:
        datos_ordenados = sorted(datos)
    if q1_cache is None:
        q1_cache = percentil(datos, 25, datos_ordenados)
    if q3_cache is None:
        q3_cache = percentil(datos, 75, datos_ordenados)
    return q3_cache - q1_cache

def sesgo(datos, media_cache=None, desviacion_cache=None):
    if media_cache is None:
        media_cache = media(datos)
    if desviacion_cache is None:
        desviacion_cache = desviacion(datos, None)
    n = len(datos)
    if desviacion_cache == 0 or n < 3:
        return 0
    return (n / ((n-1) * (n-2))) * sum(((x - media_cache) / desviacion_cache) ** 3 for x in datos)

def curtosis(datos, media_cache=None, desviacion_cache=None):
    if media_cache is None:
        media_cache = media(datos)
    if desviacion_cache is None:
        desviacion_cache = desviacion(datos, None)
    n = len(datos)
    if desviacion_cache == 0 or n < 4:
        return 0
    return (n * (n+1) / ((n-1) * (n-2) * (n-3))) * \
           sum(((x - media_cache) / desviacion_cache) ** 4 for x in datos) - \
           (3 * (n-1)**2 / ((n-2) * (n-3)))

def detectar_outliers(datos, q1_cache=None, q3_cache=None, datos_ordenados=None):
    if datos_ordenados is None:
        datos_ordenados = sorted(datos)
    if q1_cache is None:
        q1_cache = percentil(datos, 25, datos_ordenados)
    if q3_cache is None:
        q3_cache = percentil(datos, 75, datos_ordenados)
    iqr = q3_cache - q1_cache
    limite_inf = q1_cache - 1.5 * iqr
    limite_sup = q3_cache + 1.5 * iqr
    
    outliers = [x for x in datos if x < limite_inf or x > limite_sup]
    return {
        'outliers': outliers,
        'cantidad': len(outliers),
        'limite_inferior': limite_inf,
        'limite_superior': limite_sup
    }

# NUEVAS FUNCIONES ADICIONALES
def media_ponderada(datos, pesos):
    """Calcula la media ponderada"""
    if len(datos) != len(pesos):
        return None
    return sum(d * p for d, p in zip(datos, pesos)) / sum(pesos)

def desviacion_media(datos, media_cache=None):
    """Calcula la desviación media"""
    if media_cache is None:
        media_cache = media(datos)
    return sum(abs(x - media_cache) for x in datos) / len(datos)

def quartiles(datos, datos_ordenados=None):
    """Retorna Q1, Q2 (mediana), Q3"""
    if datos_ordenados is None:
        datos_ordenados = sorted(datos)
    return {
        'Q1': percentil(datos, 25, datos_ordenados),
        'Q2': percentil(datos, 50, datos_ordenados),
        'Q3': percentil(datos, 75, datos_ordenados)
    }

def rango_valor(datos):
    """Calcula el rango (máximo - mínimo)"""
    return max(datos) - min(datos)

def cantidad_elementos(datos):
    """Retorna la cantidad de elementos"""
    return len(datos)

def suma_valores(datos):
    """Retorna la suma de todos los valores"""
    return sum(datos)

# ======================================================
# OPERACIONES BIVARIADAS
# ======================================================
def correlacion_pearson(datos_x, datos_y):
    n = len(datos_x)
    media_x = media(datos_x)
    media_y = media(datos_y)
    
    numerador = sum((datos_x[i] - media_x) * (datos_y[i] - media_y) for i in range(n))
    denom_x = math.sqrt(sum((x - media_x)**2 for x in datos_x))
    denom_y = math.sqrt(sum((y - media_y)**2 for y in datos_y))
    
    if denom_x == 0 or denom_y == 0:
        return 0
    return numerador / (denom_x * denom_y)

def regresion_lineal(datos_x, datos_y):
    n = len(datos_x)
    media_x = media(datos_x)
    media_y = media(datos_y)
    
    numerador = sum((datos_x[i] - media_x) * (datos_y[i] - media_y) for i in range(n))
    denominador = sum((x - media_x)**2 for x in datos_x)
    
    if denominador == 0:
        return {'pendiente': 0, 'intercepto': media_y, 'ecuacion': f'y = {media_y:.4f}'}
    
    m = numerador / denominador
    b = media_y - m * media_x
    
    return {'pendiente': m, 'intercepto': b, 'ecuacion': f'y = {m:.4f}x + {b:.4f}'}

def r_cuadrado(datos_x, datos_y, m, b):
    media_y = media(datos_y)
    y_pred = [m * x + b for x in datos_x]
    
    ss_res = sum((datos_y[i] - y_pred[i])**2 for i in range(len(datos_y)))
    ss_tot = sum((y - media_y)**2 for y in datos_y)
    
    if ss_tot == 0:
        return 0
    return 1 - (ss_res / ss_tot)

def covarianza(datos_x, datos_y):
    media_x = media(datos_x)
    media_y = media(datos_y)
    n = len(datos_x)
    
    cov = sum((datos_x[i] - media_x) * (datos_y[i] - media_y) for i in range(n)) / (n - 1)
    return cov

def error_estandar(datos_x, datos_y, m, b):
    """Calcula el error estándar de la regresión (desviación típica de residuos)"""
    y_pred = [m * x + b for x in datos_x]
    n = len(datos_y)
    
    if n <= 2:
        return 0
    
    ss_res = sum((datos_y[i] - y_pred[i])**2 for i in range(n))
    error_std = math.sqrt(ss_res / (n - 2))
    return error_std

def correlacion_spearman(datos_x, datos_y):
    """Correlación de rangos de Spearman (no paramétrica)"""
    n = len(datos_x)
    
    # Asignar rangos a X
    rangos_x = [sorted(datos_x).index(x) + 1 for x in datos_x]
    # Asignar rangos a Y
    rangos_y = [sorted(datos_y).index(y) + 1 for y in datos_y]
    
    # Calcular Pearson sobre los rangos
    media_rx = sum(rangos_x) / n
    media_ry = sum(rangos_y) / n
    
    numerador = sum((rangos_x[i] - media_rx) * (rangos_y[i] - media_ry) for i in range(n))
    denom_x = math.sqrt(sum((r - media_rx)**2 for r in rangos_x))
    denom_y = math.sqrt(sum((r - media_ry)**2 for r in rangos_y))
    
    if denom_x == 0 or denom_y == 0:
        return 0
    return numerador / (denom_x * denom_y)

# ======================================================
# FUNCIÓN QUE EJECUTA CADA PROCESO
# ======================================================
def proceso_trabajo(nombre, datos, cache, lock, datos_y=None, datos_z=None):
    if datos_y is not None and datos_z is not None:
        clave = crear_clave(nombre, (datos, datos_y, datos_z))
    elif datos_y is not None:
        clave = crear_clave(nombre, (datos, datos_y))
    else:
        clave = crear_clave(nombre, datos)

    with lock:
        resultado_cache = cache.obtener(clave)
        if resultado_cache is not None:
            print(f"[CACHÉ HIT] {nombre}")
            return nombre, resultado_cache

    # OPERACIONES UNIVARIADAS BÁSICAS
    if nombre == "suma":
        resultado = suma(datos)
    
    elif nombre == "media":
        # Intentar reutilizar suma
        clave_suma = crear_clave("suma", datos)
        with lock:
            suma_val = cache.obtener(clave_suma)
        if suma_val is None:
            print(f"  └─ Calculando suma para media...")
            suma_val = suma(datos)
            with lock:
                cache.guardar(clave_suma, suma_val)
        else:
            print(f"  └─ Reutilizando suma desde caché para media")
        resultado = media(datos, suma_val)
    
    elif nombre == "mediana":
        resultado = mediana(datos)
    
    elif nombre == "moda":
        resultado = moda(datos)
    
    elif nombre == "maximo":
        resultado = maximo(datos)
    
    elif nombre == "minimo":
        resultado = minimo(datos)
    
    # OPERACIONES CON REUTILIZACIÓN DE CACHÉ
    elif nombre == "varianza":
        clave_media = crear_clave("media", datos)
        with lock:
            m = cache.obtener(clave_media)
        if m is None:
            print(f"  └─ Calculando media para varianza...")
            clave_suma = crear_clave("suma", datos)
            with lock:
                suma_val = cache.obtener(clave_suma)
            if suma_val is None:
                suma_val = suma(datos)
                with lock:
                    cache.guardar(clave_suma, suma_val)
            m = media(datos, suma_val)
            with lock:
                cache.guardar(clave_media, m)
        else:
            print(f"  └─ Reutilizando media desde caché para varianza")
        resultado = varianza(datos, m)
    
    elif nombre == "desviacion":
        clave_varianza = crear_clave("varianza", datos)
        with lock:
            var = cache.obtener(clave_varianza)
        if var is None:
            print(f"  └─ Calculando varianza para desviacion...")
            clave_media = crear_clave("media", datos)
            with lock:
                m = cache.obtener(clave_media)
            if m is None:
                clave_suma = crear_clave("suma", datos)
                with lock:
                    suma_val = cache.obtener(clave_suma)
                if suma_val is None:
                    suma_val = suma(datos)
                    with lock:
                        cache.guardar(clave_suma, suma_val)
                m = media(datos, suma_val)
                with lock:
                    cache.guardar(clave_media, m)
            var = varianza(datos, m)
            with lock:
                cache.guardar(clave_varianza, var)
        else:
            print(f"  └─ Reutilizando varianza desde caché para desviacion")
        resultado = desviacion(datos, var)
    
    # PERCENTILES INDIVIDUALES - Ordenar datos una sola vez
    elif nombre in ["percentil_25", "percentil_75", "percentil_90", "percentil_95"]:
        # Crear datos ordenados y guardarlo en caché
        clave_ordenados = crear_clave("datos_ordenados", datos)
        with lock:
            datos_ord = cache.obtener(clave_ordenados)
        if datos_ord is None:
            print(f"  └─ Ordenando datos para {nombre}...")
            datos_ord = sorted(datos)
            with lock:
                cache.guardar(clave_ordenados, datos_ord)
        else:
            print(f"  └─ Reutilizando datos ordenados desde caché para {nombre}")
        
        if nombre == "percentil_25":
            resultado = percentil(datos, 25, datos_ord)
        elif nombre == "percentil_75":
            resultado = percentil(datos, 75, datos_ord)
        elif nombre == "percentil_90":
            resultado = percentil(datos, 90, datos_ord)
        elif nombre == "percentil_95":
            resultado = percentil(datos, 95, datos_ord)
    
    # OPERACIONES AVANZADAS CON MÁXIMA REUTILIZACIÓN
    elif nombre == "coef_variacion":
        clave_media = crear_clave("media", datos)
        clave_desv = crear_clave("desviacion", datos)
        with lock:
            m = cache.obtener(clave_media)
            s = cache.obtener(clave_desv)
        
        if m is None:
            print(f"  └─ Calculando media para coef_variacion...")
            clave_suma = crear_clave("suma", datos)
            with lock:
                suma_val = cache.obtener(clave_suma)
            if suma_val is None:
                suma_val = suma(datos)
                with lock:
                    cache.guardar(clave_suma, suma_val)
            m = media(datos, suma_val)
            with lock:
                cache.guardar(clave_media, m)
        else:
            print(f"  └─ Reutilizando media desde caché")
        
        if s is None:
            print(f"  └─ Calculando desviacion para coef_variacion...")
            clave_varianza = crear_clave("varianza", datos)
            with lock:
                var = cache.obtener(clave_varianza)
            if var is None:
                var = varianza(datos, m)
                with lock:
                    cache.guardar(clave_varianza, var)
            s = desviacion(datos, var)
            with lock:
                cache.guardar(clave_desv, s)
        else:
            print(f"  └─ Reutilizando desviacion desde caché")
        
        resultado = coef_variacion(datos, m, s)
    
    elif nombre == "rango_intercuartilico":
        # Reutilizar datos ordenados y percentiles
        clave_ordenados = crear_clave("datos_ordenados", datos)
        clave_q1 = crear_clave("percentil_25", datos)
        clave_q3 = crear_clave("percentil_75", datos)
        
        with lock:
            datos_ord = cache.obtener(clave_ordenados)
            q1 = cache.obtener(clave_q1)
            q3 = cache.obtener(clave_q3)
        
        if datos_ord is None:
            print(f"  └─ Ordenando datos para rango_intercuartilico...")
            datos_ord = sorted(datos)
            with lock:
                cache.guardar(clave_ordenados, datos_ord)
        else:
            print(f"  └─ Reutilizando datos ordenados desde caché")
        
        if q1 is None:
            print(f"  └─ Calculando Q1 para rango_intercuartilico...")
            q1 = percentil(datos, 25, datos_ord)
            with lock:
                cache.guardar(clave_q1, q1)
        else:
            print(f"  └─ Reutilizando Q1 desde caché")
        
        if q3 is None:
            print(f"  └─ Calculando Q3 para rango_intercuartilico...")
            q3 = percentil(datos, 75, datos_ord)
            with lock:
                cache.guardar(clave_q3, q3)
        else:
            print(f"  └─ Reutilizando Q3 desde caché")
        
        resultado = rango_intercuartilico(datos, q1, q3, datos_ord)
    
    elif nombre == "sesgo":
        clave_media = crear_clave("media", datos)
        clave_desv = crear_clave("desviacion", datos)
        
        with lock:
            m = cache.obtener(clave_media)
            s = cache.obtener(clave_desv)
        
        if m is None:
            print(f"  └─ Calculando media para sesgo...")
            clave_suma = crear_clave("suma", datos)
            with lock:
                suma_val = cache.obtener(clave_suma)
            if suma_val is None:
                suma_val = suma(datos)
                with lock:
                    cache.guardar(clave_suma, suma_val)
            m = media(datos, suma_val)
            with lock:
                cache.guardar(clave_media, m)
        else:
            print(f"  └─ Reutilizando media desde caché para sesgo")
        
        if s is None:
            print(f"  └─ Calculando desviacion para sesgo...")
            clave_varianza = crear_clave("varianza", datos)
            with lock:
                var = cache.obtener(clave_varianza)
            if var is None:
                var = varianza(datos, m)
                with lock:
                    cache.guardar(clave_varianza, var)
            s = desviacion(datos, var)
            with lock:
                cache.guardar(clave_desv, s)
        else:
            print(f"  └─ Reutilizando desviacion desde caché para sesgo")
        
        resultado = sesgo(datos, m, s)
    
    elif nombre == "curtosis":
        clave_media = crear_clave("media", datos)
        clave_desv = crear_clave("desviacion", datos)
        
        with lock:
            m = cache.obtener(clave_media)
            s = cache.obtener(clave_desv)
        
        if m is None:
            print(f"  └─ Calculando media para curtosis...")
            clave_suma = crear_clave("suma", datos)
            with lock:
                suma_val = cache.obtener(clave_suma)
            if suma_val is None:
                suma_val = suma(datos)
                with lock:
                    cache.guardar(clave_suma, suma_val)
            m = media(datos, suma_val)
            with lock:
                cache.guardar(clave_media, m)
        else:
            print(f"  └─ Reutilizando media desde caché para curtosis")
        
        if s is None:
            print(f"  └─ Calculando desviacion para curtosis...")
            clave_varianza = crear_clave("varianza", datos)
            with lock:
                var = cache.obtener(clave_varianza)
            if var is None:
                var = varianza(datos, m)
                with lock:
                    cache.guardar(clave_varianza, var)
            s = desviacion(datos, var)
            with lock:
                cache.guardar(clave_desv, s)
        else:
            print(f"  └─ Reutilizando desviacion desde caché para curtosis")
        
        resultado = curtosis(datos, m, s)
    
    elif nombre == "outliers":
        # Reutilizar datos ordenados y percentiles
        clave_ordenados = crear_clave("datos_ordenados", datos)
        clave_q1 = crear_clave("percentil_25", datos)
        clave_q3 = crear_clave("percentil_75", datos)
        
        with lock:
            datos_ord = cache.obtener(clave_ordenados)
            q1 = cache.obtener(clave_q1)
            q3 = cache.obtener(clave_q3)
        
        if datos_ord is None:
            print(f"  └─ Ordenando datos para outliers...")
            datos_ord = sorted(datos)
            with lock:
                cache.guardar(clave_ordenados, datos_ord)
        else:
            print(f"  └─ Reutilizando datos ordenados desde caché")
        
        if q1 is None:
            print(f"  └─ Calculando Q1 para outliers...")
            q1 = percentil(datos, 25, datos_ord)
            with lock:
                cache.guardar(clave_q1, q1)
        else:
            print(f"  └─ Reutilizando Q1 desde caché")
        
        if q3 is None:
            print(f"  └─ Calculando Q3 para outliers...")
            q3 = percentil(datos, 75, datos_ord)
            with lock:
                cache.guardar(clave_q3, q3)
        else:
            print(f"  └─ Reutilizando Q3 desde caché")
        
        resultado = detectar_outliers(datos, q1, q3, datos_ord)
    
    # NUEVAS OPERACIONES
    elif nombre == "rango":
        resultado = rango_valor(datos)
    
    elif nombre == "des_media":
        clave_media = crear_clave("media", datos)
        with lock:
            m = cache.obtener(clave_media)
        if m is None:
            m = media(datos)
            with lock:
                cache.guardar(clave_media, m)
        resultado = desviacion_media(datos, m)
    
    elif nombre == "quartiles":
        clave_ordenados = crear_clave("datos_ordenados", datos)
        with lock:
            datos_ord = cache.obtener(clave_ordenados)
        if datos_ord is None:
            datos_ord = sorted(datos)
            with lock:
                cache.guardar(clave_ordenados, datos_ord)
        resultado = quartiles(datos, datos_ord)
    
    elif nombre == "percentiles":
        clave_ordenados = crear_clave("datos_ordenados", datos)
        with lock:
            datos_ord = cache.obtener(clave_ordenados)
        if datos_ord is None:
            datos_ord = sorted(datos)
            with lock:
                cache.guardar(clave_ordenados, datos_ord)
        resultado = {
            'p10': percentil(datos, 10, datos_ord),
            'p25': percentil(datos, 25, datos_ord),
            'p50': percentil(datos, 50, datos_ord),
            'p75': percentil(datos, 75, datos_ord),
            'p90': percentil(datos, 90, datos_ord),
            'p95': percentil(datos, 95, datos_ord)
        }
    
    elif nombre == "min_max":
        resultado = {
            'minimo': minimo(datos),
            'maximo': maximo(datos),
            'cantidad': cantidad_elementos(datos),
            'suma': suma_valores(datos)
        }
    
    # OPERACIONES BIVARIADAS
    elif nombre == "correlacion" and datos_y is not None:
        resultado = correlacion_pearson(datos, datos_y)
    
    elif nombre == "regresion" and datos_y is not None:
        resultado = regresion_lineal(datos, datos_y)
    
    elif nombre == "r_cuadrado" and datos_y is not None:
        clave_regresion = crear_clave("regresion", (datos, datos_y))
        with lock:
            reg = cache.obtener(clave_regresion)
        if reg is None:
            print(f"  └─ Calculando regresion para r_cuadrado...")
            reg = regresion_lineal(datos, datos_y)
            with lock:
                cache.guardar(clave_regresion, reg)
        else:
            print(f"  └─ Reutilizando regresion desde caché para r_cuadrado")
        resultado = r_cuadrado(datos, datos_y, reg['pendiente'], reg['intercepto'])
    
    elif nombre == "covarianza" and datos_y is not None:
        resultado = covarianza(datos, datos_y)
    
    elif nombre == "error_estandar" and datos_y is not None:
        clave_regresion = crear_clave("regresion", (datos, datos_y))
        with lock:
            reg = cache.obtener(clave_regresion)
        if reg is None:
            print(f"  └─ Calculando regresion para error_estandar...")
            reg = regresion_lineal(datos, datos_y)
            with lock:
                cache.guardar(clave_regresion, reg)
        else:
            print(f"  └─ Reutilizando regresion desde caché para error_estandar")
        resultado = error_estandar(datos, datos_y, reg['pendiente'], reg['intercepto'])
    
    elif nombre == "spearman" and datos_y is not None:
        resultado = correlacion_spearman(datos, datos_y)
    
    else:
        resultado = None

    with lock:
        cache.guardar(clave, resultado)
        print(f"[CACHÉ MISS] {nombre} - guardado en caché")

    return nombre, resultado

# ======================================================
# PROGRAMA PRINCIPAL
# ======================================================
def main():
    mp.freeze_support()

    print("=" * 60)
    print("ANÁLISIS ESTADÍSTICO PARALELO AVANZADO")
    print("=" * 60)
    print("\n1. Análisis Univariado (un conjunto de datos)")
    print("2. Análisis Bivariado (dos conjuntos de datos - correlación y regresión)")
    opcion = int(input("\nSeleccione una opción (1 o 2): "))

    if opcion == 1:
        # ANÁLISIS UNIVARIADO
        print("\n--- ANÁLISIS UNIVARIADO ---")
        n = int(input("Cantidad de datos (1–30): "))
        datos = [float(input(f"Dato {i+1}: ")) for i in range(n)]

        operaciones = [
            "suma", "media", "mediana", "moda",
            "varianza", "desviacion", "maximo", "minimo",
            "percentil_25", "percentil_75", "percentil_90", "percentil_95",
            "coef_variacion", "rango_intercuartilico", 
            "sesgo", "curtosis", "outliers"
        ]

        cache_manager = BaseManager()
        cache_manager.start()
        cache = cache_manager.CacheLRU(capacidad=10)#tamaño de memoria
        
        sync_manager = Manager()#para objetos de sincronización
        lock = sync_manager.Lock()

        print("\n[PROCESANDO EN PARALELO...]")
        inicio = time.time()

        with mp.Pool(mp.cpu_count()) as pool:
            args = [(op, datos, cache, lock) for op in operaciones]#lista de tuplas
            resultados = pool.starmap(proceso_trabajo, args)#distribuye las tareas

        fin = time.time()

        print("\n" + "=" * 60)
        print("RESULTADOS DEL ANÁLISIS UNIVARIADO")
        print("=" * 60)
        
        print("\n--- ESTADÍSTICAS BÁSICAS ---")
        for nombre, valor in resultados:
            if nombre in ["suma", "media", "mediana", "moda", "maximo", "minimo"]:
                print(f"{nombre.upper()}: {valor}")
        
        print("\n--- MEDIDAS DE DISPERSIÓN ---")
        for nombre, valor in resultados:
            if nombre in ["varianza", "desviacion", "rango_intercuartilico", "coef_variacion"]:
                if isinstance(valor, float):
                    print(f"{nombre.replace('_', ' ').upper()}: {valor:.4f}")
                else:
                    print(f"{nombre.replace('_', ' ').upper()}: {valor}")
        
        print("\n--- PERCENTILES ---")
        for nombre, valor in resultados:
            if "percentil" in nombre:
                print(f"{nombre.replace('_', ' ').upper()}: {valor:.4f}")
        
        print("\n--- FORMA DE LA DISTRIBUCIÓN ---")
        for nombre, valor in resultados:
            if nombre in ["sesgo", "curtosis"]:
                print(f"{nombre.upper()}: {valor:.4f}")
        
        print("\n--- DETECCIÓN DE OUTLIERS ---")
        for nombre, valor in resultados:
            if nombre == "outliers":
                print(f"OUTLIERS ENCONTRADOS: {valor['cantidad']}")
                print(f"VALORES OUTLIERS: {valor['outliers']}")
                print(f"LÍMITE INFERIOR: {valor['limite_inferior']:.4f}")
                print(f"LÍMITE SUPERIOR: {valor['limite_superior']:.4f}")

        print(f"\n{'=' * 60}")
        print(f"TIEMPO TOTAL: {fin - inicio:.4f} segundos")
        print(f"NÚCLEOS UTILIZADOS: {mp.cpu_count()}")
        print(f"{'=' * 60}")
        
        cache_manager.shutdown()

    elif opcion == 2:
        # ANÁLISIS BIVARIADO
        print("\n--- ANÁLISIS BIVARIADO ---")
        n = int(input("Cantidad de datos (ambos conjuntos deben tener el mismo tamaño): "))
        
        print("\nConjunto X:")
        datos_x = [float(input(f"X{i+1}: ")) for i in range(n)]
        
        print("\nConjunto Y:")
        datos_y = [float(input(f"Y{i+1}: ")) for i in range(n)]

        operaciones_bivariadas = ["correlacion", "regresion", "r_cuadrado"]

        cache_manager = BaseManager()
        cache_manager.start()
        cache = cache_manager.CacheLRU(capacidad=10)
        
        sync_manager = Manager()
        lock = sync_manager.Lock()

        print("\n[PROCESANDO EN PARALELO...]")
        inicio = time.time()

        with mp.Pool(mp.cpu_count()) as pool:
            args = [(op, datos_x, cache, lock, datos_y) for op in operaciones_bivariadas]
            resultados = pool.starmap(proceso_trabajo, args)

        fin = time.time()

        print("\n" + "=" * 60)
        print("RESULTADOS DEL ANÁLISIS BIVARIADO")
        print("=" * 60)
        
        for nombre, valor in resultados:
            if nombre == "correlacion":
                print(f"\nCORRELACIÓN DE PEARSON: {valor:.4f}")
                if valor > 0.7:
                    print("  → Correlación positiva FUERTE")
                elif valor > 0.3:
                    print("  → Correlación positiva MODERADA")
                elif valor > -0.3:
                    print("  → Correlación DÉBIL o nula")
                elif valor > -0.7:
                    print("  → Correlación negativa MODERADA")
                else:
                    print("  → Correlación negativa FUERTE")
            
            elif nombre == "regresion":
                print(f"\nREGRESIÓN LINEAL:")
                print(f"  Ecuación: {valor['ecuacion']}")
                print(f"  Pendiente (m): {valor['pendiente']:.4f}")
                print(f"  Intercepto (b): {valor['intercepto']:.4f}")
            
            elif nombre == "r_cuadrado":
                print(f"\nCOEFICIENTE DE DETERMINACIÓN (R²): {valor:.4f}")
                print(f"  → El modelo explica el {valor*100:.2f}% de la variabilidad")

        print(f"\n{'=' * 60}")
        print(f"TIEMPO TOTAL: {fin - inicio:.4f} segundos")
        print(f"NÚCLEOS UTILIZADOS: {mp.cpu_count()}")
        print(f"{'=' * 60}")
        
        cache_manager.shutdown()#cerrar cache

    else:
        print("Opción no válida")

if __name__ == "__main__":
  main()
