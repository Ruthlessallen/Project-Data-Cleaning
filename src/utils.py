import re
import pandas as pd
import ast


def limpiar_barrio(barrio):
    # Limpia un string de barrio, descartando nulos y quedándose siempre con la zona más específica, es decir, con el primer elemento despeus de la coma en la columna neighborhood.
    barrio_str = str(barrio).strip()
    lista_nulos = ["0", ".", "null", "nan", "none", ""]
    if not barrio_str or barrio_str.lower() in lista_nulos:
        return "Unknown"
    separacion = barrio_str.split(",")
    barrio_limpio = separacion[0].strip()
    if barrio_limpio.lower() in lista_nulos:
        return "Unknown"
    return barrio_limpio


# Busca un precio válido dentro de la descripción de la vivienda si el precio actual no es válido.
def rescate_desc_precio(fila):
    # Si ya tiene un precio válido (mayor a 30.000€), no hacemos nada
    if pd.notna(fila["price"]) and fila["price"] > 30000:
        return fila["price"]
    texto = str(fila["description"]).lower()
    # Busca números que tengan entre 5 y 8 dígitos
    patron_venta = (
        r"(?:price|sale|offer|from|at)?\s?[:\-]?\s?(\d{2,3}(?:[.,]\d{3})+|\d{5,8})\s?€"
    )
    match = re.search(patron_venta, texto)
    if match:
        valor_str = match.group(1)
        valor_limpio = valor_str.replace(".", "").replace(",", "")
        try:
            precio = float(valor_limpio)
            # Evitamos pillar números de teléfono o códigos postales
            if 30000 < precio < 15000000:
                return precio
        except:
            pass
    # Si no encontró nada útil, devolvemos lo que había (NaN o 0)
    return fila["price"]


# Búsqueda y encuentro de elementos en la columna de features
def corregirLista(lista):
    if isinstance(lista, list):
        return lista
    try:
        return ast.literal_eval(str(lista))
    except:
        return []


# Búsqueda y encuentro de elementos en la columna de info_features
def corregirInfo_features(lista):
    if isinstance(lista, list):
        return lista
    try:
        return ast.literal_eval(str(lista))
    except:
        return []


# Extracción de metros en feature
def extraerMetros(lista):
    if not isinstance(lista, list) or len(lista) == 0:
        return None
    else:
        built = None
        floor = None
        sublista = []
        for sub in lista:
            if isinstance(sub, list):
                sublista.extend(sub)
            else:
                sublista.append(sub)
        for elemento in sublista:
            minus = str(elemento).lower()
            if "m²" in minus or "m2" in minus:
                corte_metro = minus.split("m")[0]
                metro_sucio = "".join(
                    filter(lambda x: x.isdigit() or x in ",.", corte_metro)
                )
                metro_sucio = metro_sucio.replace(".", "").replace(",", ".")
                metro_limpio = pd.to_numeric(metro_sucio, errors="coerce")
                if "floor area" in minus:
                    floor = metro_limpio
                elif "built" in minus:
                    built = metro_limpio
    return (
        floor or built or "Unknown"
    )  # Intentamos quedarnos con los metros habitables, si no, con los construidos


# Extracción de metros en info_feature, en caso de que no aparezca en la columna de feature
def rescate_info_metros(fila):
    if pd.notna(fila["mt_sq"]) and fila["mt_sq"] != "Unknown" and fila["mt_sq"] > 0:
        return fila["mt_sq"]
    if isinstance(fila["info_features"], list):
        for elemento in fila["info_features"]:
            minus = str(elemento).lower()
            if "m²" in minus or "m2" in minus:
                corte = minus.split("m")[0]
                metro_limpio = "".join(
                    filter(lambda x: x.isdigit() or x in ",.", corte)
                )
                metro_limpio = metro_limpio.replace(".", "").replace(",", ".")
                try:
                    return float(metro_limpio)
                except:
                    continue
    return fila["mt_sq"]


# Extracción de metros de la columna description en caso de que no se encuentre en info_fetaure
def rescate_desc_metros(fila):
    if pd.notna(fila["mt_sq"]) and fila["mt_sq"] != "Unknown" and fila["mt_sq"] > 0:
        return fila["mt_sq"]
    texto = str(fila["description"]).lower()
    patron = r"(\d+(?:[.,]\d+)?)\s*.{0,20}?\s*(?:m2|m²|sqm|sq m|square meters)"
    coincidencias = re.findall(patron, texto)
    if coincidencias:
        valores = []
        for c in coincidencias:
            num = c.replace(",", ".")
            try:
                valor = float(num)
                if 20 < valor < 1000:
                    valores.append(
                        valor
                    )  # Descartamos valores exagerados o demasiado pequeños por ser inhabitables
            except:
                continue
        if valores:
            if "useful" in texto or "living area" in texto:
                return min(valores)  # Intentamos sacar los metros utiles
            return max(valores)
    return fila["mt_sq"]


# Extracción de baños en feature
def extraerBanos(lista):
    if not isinstance(lista, list) or len(lista) == 0:
        return None
    else:
        banos_limpio = None
        sublista = []
        for sub in lista:
            if isinstance(sub, list):
                sublista.extend(sub)
            else:
                sublista.append(sub)

        for elemento in sublista:
            minus = str(elemento).lower()
            if "bath" in minus:
                corte_banos = minus.split("bath")[0]
                banos_sucio = "".join(filter(lambda x: x.isdigit(), corte_banos))
                banos_limpio = pd.to_numeric(banos_sucio, errors="coerce")

        return banos_limpio


# Extracción de baños en info_feature
def rescate_info_banos(fila):
    if pd.notna(fila["bathroom"]) and fila["bathroom"] > 0:
        return fila["bathroom"]

    if isinstance(fila["info_features"], list):
        for elemento in fila["info_features"]:
            minus = str(elemento).lower()
            if "bath" in minus or "bathroom" in minus or "bathrooms" in minus:
                limpio = "".join(filter(lambda x: x.isdigit(), minus))
                try:
                    valor = int(limpio)
                    if valor > 0:
                        return valor
                except:
                    continue
    return fila["bathroom"]


# Extracción de baños en descripción
def rescate_desc_banos(fila):
    if pd.notna(fila["bathroom"]) and fila["bathroom"] > 0:
        return fila["bathroom"]

    minus = str(fila["description"]).lower()

    traductor = {
        "one": 1,
        "two": 2,
        "three": 3,
        "un ": 1,
        "dos ": 2,
        "tres ": 3,
        "single bathroom": 1,
        "double bathroom": 2,
    }

    for palabra, valor in traductor.items():
        if (
            f"{palabra} bath" in minus
            or f"{palabra} bathroom" in minus
            or f"{palabra} bathrooms" in minus
        ):
            return valor

    match = re.search(r"(\d+)\s*(?:bath|baño|toilet|aseo|bathroom|bathrooms)", minus)
    if match:
        valor = int(match.group(1))
        if 0 < valor < 10:
            return valor

    return fila["bathroom"]


# Extracción de habitaciones en features
def extraerHabitaciones(lista):
    if not isinstance(lista, list) or len(lista) == 0:
        return None
    else:
        hab_limpio = None
        sublista = []
        for sub in lista:
            if isinstance(sub, list):
                sublista.extend(sub)
            else:
                sublista.append(sub)
        for elemento in sublista:
            minus = str(elemento).lower()
            if "bed" in minus or "bedroom" in minus:
                corte_hab = minus.split("bed")[0]
                hab_sucio = "".join(filter(lambda x: x.isdigit(), corte_hab))
                hab_limpio = pd.to_numeric(hab_sucio, errors="coerce")
    return hab_limpio


# Extracción de habitaciones en info_features
def rescate_info_habitaciones(fila):
    if pd.notna(fila["bedroom"]) and fila["bedroom"] > 0:
        return fila["bedroom"]
    if isinstance(fila["info_features"], list):
        for elemento in fila["info_features"]:
            minus = str(elemento).lower()
            if "bed" in minus or "bed." in minus or "bedroom" in minus:
                limpio = "".join(filter(lambda x: x.isdigit(), minus))
                try:
                    valor = int(limpio)
                    if valor > 0:
                        return valor
                except:
                    continue
    return fila["bedroom"]


# Extracción de habitaciones en la descripción
def rescate_desc_hab(fila):
    if pd.notna(fila["bedroom"]) and fila["bedroom"] > 0:
        return fila["bedroom"]
    texto = str(fila["description"]).lower()
    traductor = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "una": 1,
        "dos": 2,
        "tres": 3,
        "cuatro": 4,
        "cinco": 5,
        "single": 1,
        "double": 1,
        "studio": 1,
        "loft": 1,
    }
    for palabra, valor in traductor.items():
        if (
            f"{palabra} bedroom" in texto
            or f"{palabra} hab" in texto
            or f"{palabra} dorm" in texto
        ):
            return valor

    match = re.search(r"(\d+)\s*(?:bed|bedroom|br|dorm|hab|room)", texto)
    if match:
        val = int(match.group(1))
        if 0 < val < 15:  # Filtro para no pillar "20 rooms" (un hotel)
            return val

    # Si no hay nada, devolvemos lo que había
    return fila["bedroom"]


# Extracción de año en features buscando 'built in'
def extraerAnio(lista):
    if not isinstance(lista, list) or len(lista) == 0:
        return None
    else:
        sublista = []
        for sub in lista:
            if isinstance(sub, list):
                sublista.extend(sub)
            else:
                sublista.append(sub)

        for elemento in sublista:
            minusculas = str(elemento).lower()
            if "built in" in minusculas:
                anio_sucio = "".join(filter(lambda x: x.isdigit(), minusculas))
                return pd.to_numeric(anio_sucio, errors="coerce")
    return None


# Extracción de ascensor en features
def extraer_ascensor(lista):
    texto = str(lista).lower()
    if "with lift" in texto:
        return 1
    if "no lift" in texto:
        return 0
    return -1  # Usamos -1 si no ha encontrado ninguno


# Extracción de ascensor en info_features
def rescate_info_ascensor(fila):
    if fila["lift"] != -1:
        return fila["lift"]
    if isinstance(fila["info_features"], list):
        texto_info = " ".join(map(str, fila["info_features"])).lower()
        if "with lift" in texto_info:
            return 1
        if "no lift" in texto_info or "without lift" in texto_info:
            return 0

    # Si sigue sin aparecer nada, lo dejamos como que no tiene
    return 0


# Extracción de ascensor en la descripción
def rescatar_desc_ascensor(fila):
    if pd.notna(fila["lift"]) and fila["lift"] != -1:
        return fila["lift"]

    texto = str(fila["description"]).lower()

    # Palabras que confirman que SÍ tiene
    si_tiene = [
        "with lift",
        "with elevator",
        "building with elevator",
        "has lift",
        "dispone de ascensor",
        "con ascensor",
    ]
    # Palabras que confirman que NO tiene
    no_tiene = [
        "without lift",
        "no lift",
        "without elevator",
        "no elevator",
        "sin ascensor",
        "no dispone de ascensor",
    ]

    for word in no_tiene:
        if word in texto:
            return 0  # Importante chequear el "NO" primero

    for word in si_tiene:
        if word in texto:
            return 1

    return None


# Extracción del estado de la vivienda en features
def extraerEstado(lista):
    if not isinstance(lista, list) or len(lista) == 0:
        return "Unknown"

    sublista = []
    for sub in lista:
        if isinstance(sub, list):
            sublista.extend(sub)
        else:
            sublista.append(sub)

    for elemento in sublista:
        minusculas = str(elemento).lower()
        if "good condition" in minusculas:
            return "Good condition"
        elif "renovating" in minusculas:
            return "To reform"
        elif "new housing" in minusculas:
            return "New housing development"
    return "Unknown"


# Extracción del estado de la vivienda en la descripción
def rescatar_desc_estado(fila):
    if fila["condition"] != "Unknown" and pd.notna(fila["condition"]):
        return fila["condition"]

    texto = str(fila["description"]).lower()

    keywords_reforma = [
        "to reform",
        "needs renovation",
        "to be renovated",
        "original condition",
        "to update",
        "needs updating",
    ]
    keywords_bueno = [
        "newly renovated",
        "brand new",
        "completely refurbished",
        "excellent condition",
        "ready to move in",
        "fully renovated",
    ]
    keyword_nuevo = ["new housing", "new housing development"]

    if any(word in texto for word in keywords_reforma):
        return "To reform"

    if any(word in texto for word in keywords_bueno):
        return "Good condition"

    if any(word in texto for word in keyword_nuevo):
        return "New housing development"

    return "Unknown"


# Unión categorías de estado para evitar duplicados tipográficos
def pulir_condicion(valor):
    v = str(valor)
    if "needs renovating" in v.lower() or "to reform" in v.lower():
        return "To reform"
    if "good condition" in v.lower():
        return "Good condition"
    if "new housing" in v.lower():
        return "New housing development"
    return "Unknown"


# Extracción del número de piso y la altura
def extraerPlanta(lista):
    if not isinstance(lista, list) or len(lista) == 0:
        return "Unknown", "Unknown"

    sublista = []
    for sub in lista:
        if isinstance(sub, list):
            sublista.extend(sub)
        else:
            sublista.append(sub)

    for el in sublista:
        txt = str(el).lower()
        # Pasamos si es 'floor area' (metros) u otro ruido
        if any(ruido in txt for ruido in ["area", "m²", "garden", "green areas"]):
            continue
        if txt.strip() == "exterior" or txt.strip() == "interior":
            continue

        planta_num = "Unknown"
        if "basement" in txt or "-1" in txt:
            planta_num = "-1 (Basement)"
        elif "ground floor" in txt:
            planta_num = "0 (Groundfloor)"
        elif "mezzanine" in txt:
            planta_num = "0.5 (Mid floor)"
        elif "floor" in txt:
            # Extraemos la primera palabra: '1st', '10th', ...
            planta_num = txt.split()[0]

        if planta_num != "Unknown":
            estilo = "Unknown"
            p_low = planta_num.lower()

            if any(
                x in p_low
                for x in ["-1", "0 (groundfloor)", "ground", "mezzanine", "0.5"]
            ):
                estilo = "Low"
            elif any(x in p_low for x in ["1st", "2nd", "3rd", "4th", "5th"]):
                estilo = "Estandar"
            else:
                estilo = "High"

            return planta_num, estilo

    return "Unknown", "Unknown"


# Rescate de la planta de info_features
def rescate_info_planta(fila):
    planta = fila["num_floor"]
    estilo = fila["height"]

    if planta == "Unknown" and isinstance(fila["info_features"], list):
        texto_info = " ".join(fila["info_features"]).lower()

        if "floor" in texto_info:
            palabras = texto_info.split()
            for i, word in enumerate(palabras):
                if "floor" in word and i > 0:
                    planta = palabras[i - 1]
                    if any(x in planta for x in ["1st", "2nd", "3rd", "4th", "5th"]):
                        estilo = "Estandar"
                    else:
                        estilo = "High"
                    break
        elif "ground" in texto_info:
            planta = "0 (Groundfloor)"
            estilo = "Groundfloor"

    return pd.Series([planta, estilo])


# Extracción de la planta en la descripción
def rescate_desc_planta(fila):
    if fila["num_floor"] != "Unknown":
        return pd.Series([fila["num_floor"], fila["height"]])

    texto = str(fila["description"]).lower()

    if any(x in texto for x in ["ground floor", "low floor", "bajos"]):
        return pd.Series(["0 (Groundfloor)", "Groundfloor"])
    if any(x in texto for x in ["penthouse", "top floor", "mansard"]):
        return pd.Series(["Atic", "High"])
    if any(x in texto for x in ["mezzanine", "street level", "basement"]):
        return pd.Series(["0.5 (Entresuelo)", "Bajo"])

    match = re.search(r"(\d+)(?:st|nd|rd|th)?\s*floor", texto)
    if match:
        num_planta = match.group(1)
        num_int = int(num_planta)

        if num_int == 0:
            estilo = "Groundfloor"
        elif 1 <= num_int <= 5:
            estilo = "Estandar"
        else:
            estilo = "High"

        return pd.Series([f"{num_planta}th", estilo])

    return pd.Series(["Unknown", "Unknown"])


# Escanea el título y la descripción buscando palabras clave para determinar si el piso está disponible, alquilado o está ocupado.
def clasificar_habitabilidad(fila):

    texto = (str(fila["title"]) + " " + str(fila["description"])).lower()

    riesgo_legal = [
        "squat",
        "occupied without",
        "illegaly occupied",
        "no possession",
        "without possession",
        "auction",
        "foreclosure",
        "no certificate of occupancy",
        "without certificate",
        "no cedula",
        "lifetime right",
        "usufruct",
        "illegal",
        "eviction",
        "occupied property",
        "bare ownership",
        "asset without possession",
        "illegal occupancy",
    ]

    alquilado = [
        "is rented",
        "currently rented",
        "with tenants",
        "occupied by tenant",
        "lease agreement",
        "investment opportunity with tenant",
        "profitability",
        "yield",
        "end of contract",
    ]

    for word in riesgo_legal:
        if word in texto:
            return "Occupied/without certificate"

    for word in alquilado:
        if word in texto:
            return "Rented"

    return "Available"
