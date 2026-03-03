import numpy as np
import pandas as pd
from src.utils import (
    extraerMetros,
    rescate_info_metros,
    rescate_desc_metros,
    extraerBanos,
    rescate_info_banos,
    rescate_desc_banos,
    extraerHabitaciones,
    rescate_info_habitaciones,
    rescate_desc_hab,
    extraerAnio,
    extraer_ascensor,
    rescate_info_ascensor,
    rescatar_desc_ascensor,
    extraerEstado,
    rescatar_desc_estado,
    pulir_condicion,
    extraerPlanta,
    rescate_info_planta,
    rescate_desc_planta,
    clasificar_habitabilidad,
)


"""
Crea la columna property_type buscando patrones en las columnas title y description. 
Se definen 5 tipos de casa. Además, para más adelante, si un estudio aparece como que tiene 2 o 3 habitaciones, asumimos que es un error 
(ya que los estudios son de 1 habitación a lo sumo) y cambiará a 1 habitación.
"""

def create_property_type_feature(df):
    df["property_type"] = "Desconocido"

    tipos_vivienda = {
        "Flat": "flat|apartament|apartamento|apartment|ground floor|bajos|ground|loft|piso",
        "Studio": "studio|estudio",
        "Penthouse": "penthouse|ático|atico",
        "Duplex": "duplex|dúplex",
        "House": "house|casa|estate|villa|chalet|masia",
    }

    for tipo, patron in tipos_vivienda.items():
        # Primero buscamos en el título
        mask_title = df["title"].str.contains(patron, case=False, na=False)
        df.loc[mask_title, "property_type"] = tipo

        # Si sigue siendo desconocido, buscamos en la descripción
        mask_desc = (df["property_type"] == "Desconocido") & (
            df["description"].str.contains(patron, case=False, na=False)
        )
        df.loc[mask_desc, "property_type"] = tipo

    return df


# Creación de la columna mt_sq extrayendo en cascada de features, info_features y description.
def create_sqm_feature(df):
    df["mt_sq"] = df["features"].apply(extraerMetros)

    df["mt_sq"] = df.apply(rescate_info_metros, axis=1)

    df["mt_sq"] = df.apply(rescate_desc_metros, axis=1)

    df["mt_sq"] = np.where(df["mt_sq"] == "Unknown", np.nan, df["mt_sq"])
    df["mt_sq"] = pd.to_numeric(df["mt_sq"], errors="coerce")

    return df


# Creación de la columna bathroom extrayendo datos en cascada y asumiendo 1 baño por defecto.
def create_bathroom_feature(df):

    df["bathroom"] = df["features"].apply(extraerBanos)

    df["bathroom"] = df.apply(rescate_info_banos, axis=1)
    df["bathroom"] = df.apply(rescate_desc_banos, axis=1)

    df["bathroom"] = pd.to_numeric(df["bathroom"], errors="coerce").fillna(1)
    df["bathroom"] = df["bathroom"].astype(int)

    return df


# Creación de la columna bedroom extrayendo datos en cascada y cruzando con el tipo de propiedad.
def create_bedroom_feature(df):

    df["bedroom"] = df["features"].apply(extraerHabitaciones)

    df["bedroom"] = df.apply(rescate_info_habitaciones, axis=1)
    df["bedroom"] = df.apply(rescate_desc_hab, axis=1)

    mask_estudio = (df["property_type"] == "Studio") & (df["bedroom"].fillna(0) == 0) #Lo que hemos comentado antes, lo implementamos, si es un estudio entonces solo tiene 1 habitación
    df.loc[mask_estudio, "bedroom"] = 1

    df["bedroom"] = pd.to_numeric(df["bedroom"], errors="coerce").fillna(1)
    df["bedroom"] = df["bedroom"].astype(int)

    return df


# Creación de la columna year_construction extrayendo el dato exclusivamente de features.
def create_year_construction_feature(df):
    df["year_construction"] = df["features"].apply(extraerAnio)
    df["year_construction"] = df["year_construction"].astype("Int64")

    return df


# Creación de la columna lift, si tiene ascensor entonces lift=1, si no, o no lo sabemos, asumimos que no tiene ascensor, y por lo tanto es lift=0
def create_lift_feature(df):
    df["lift"] = df["features"].apply(extraer_ascensor)

    df["lift"] = df.apply(rescate_info_ascensor, axis=1)

    df["lift"] = df.apply(rescatar_desc_ascensor, axis=1)

    df["lift"] = pd.to_numeric(df["lift"], errors="coerce").fillna(0).astype(int)

    return df


# Creación de la columna condition, en este caso, lo que hacemos es crear 3 estados diferentes: New development housing, good condition y to reform
def create_condition_feature(df):

    df["condition"] = df["features"].apply(extraerEstado)

    df["condition"] = df.apply(rescatar_desc_estado, axis=1)

    df["condition"] = df["condition"].apply(pulir_condicion)

    return df


# Creación simultáneamente las columnas num_floor y height.
def create_floor_features(df):

    df[["num_floor", "height"]] = df["features"].apply(
        lambda x: pd.Series(extraerPlanta(x))
    )

    mask = df["num_floor"] == "Unknown"
    if mask.sum() > 0:
        df.loc[mask, ["num_floor", "height"]] = df[mask].apply(
            rescate_info_planta, axis=1
        )

    mask = df["num_floor"] == "Unknown"
    if mask.sum() > 0:
        df.loc[mask, ["num_floor", "height"]] = df[mask].apply(
            rescate_desc_planta, axis=1
        )

    return df


# Crea la columna habitability revisando la columna de description
def create_habitability_feature(df):

    df["habitability"] = df.apply(clasificar_habitabilidad, axis=1)

    return df
