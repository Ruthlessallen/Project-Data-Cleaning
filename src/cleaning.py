import pandas as pd
import numpy as np
from src.utils import limpiar_barrio, rescate_desc_precio
from src.utils import corregirLista, corregirInfo_features


def standardize_column_names(df):
    # Quita espacios en blancos
    df.columns = df.columns.str.strip()
    return df


""" Limpieza de la columna id
En este caso lo que vamos a hacer es limpiar la columna, pasaremos los nulos y 0 a NaN para mas adelante asignarle un número nuevo.
Este numero nuevo se determinará por el último id máximo que haya en la columna.
Con esto, evitamos eliminar y/o quedarnos con elementos nulos en la columna, haciendola totalmente usable.
"""

def clean_id_column(df):
    # Rellena los IDs nulos o iguales a 0 con una secuencia numérica continuando desde el ID máximo existente.
    # Convertimos a numérico (los "NULL" o textos raros pasarán a NaN automáticamente)
    df["id"] = pd.to_numeric(df["id"], errors="coerce")

    # Los que son exactamente 0 los convertimos a NaN 
    df.loc[df["id"] == 0, "id"] = np.nan
    df.loc[df["id"].isna(), "id"] = np.nan

    # Calculamos el ID máximo real
    id_max = pd.to_numeric(df["id"], errors="coerce").max()

    # Buscamos dónde están los nulos definitivos
    mask_nulos = df["id"].isna()

    # Generamos la nueva secuencia
    nuevo_inicio = int(id_max) + 1
    nuevos_ids = range(nuevo_inicio, nuevo_inicio + mask_nulos.sum())

    # Asignamos y pasamos a entero
    df.loc[mask_nulos, "id"] = nuevos_ids
    df["id"] = df["id"].astype(int)

    return df


# Limpieza de la columna title
def clean_title_column(df):
    # Limpia los nulos y estandariza el texto de la columna title.
    df.loc[df["title"].isin(["0", ".", "NULL", " "]), "title"] = "Desconocido"
    df["title"] = df["title"].fillna("Desconocido").str.strip().str.capitalize()

    return df


""" Limpieza de barrios.
Aquí tenemos en neighborhood una gran cantidad de barrios en Barcelona, es por ello que para poder acortar un poco el listado, cogeremos los 50 barrios
que más aparecen y los vamos a agrupar, todos los demás formarán parte de directamente de Barcelona. 
Además, buscaremos después de la columna neighborhood, dentro de title, ya que muchas veces está escrito el barrio, así que en aquellas filas donde en neighborhood
esté nulo podremos recuperarlo en title. 
"""
def clean_neighborhood_column(df):
    # Limpia y estandariza la columna neighborhood rescatando datos del título.
    # Aplicamos la función
    df["neighborhood"] = df["neighborhood"].apply(limpiar_barrio)
    df["neighborhood"] = df["neighborhood"].str.capitalize()

    # Seleccionamos los 50 primeros barrios
    top_50_barrios = df["neighborhood"].value_counts().head(50).index.tolist()

    # Rescate desde title
    rescate_titulo = (
        df["title"]
        .astype(str)
        .str.split(" in ")
        .str[-1]
        .str.split(",")
        .str[0]
        .str.strip()
        .str.capitalize()
    )

    # Rellenar los vacíos con lo que hemos rescatado
    mask_vacio = (
        df["neighborhood"].isin(["Nan", "nan", "None", "0", ".", "NULL", "", "Unknown"])
        | df["neighborhood"].isna()
    )
    df.loc[mask_vacio, "neighborhood"] = rescate_titulo

    # Si no esta dentro de los 50 barrios, se queda como "Barcelona"
    mask_no_top = ~df["neighborhood"].isin(top_50_barrios)
    df.loc[mask_no_top, "neighborhood"] = "Barcelona"

    return df


# Limpieza de la columna d eprecios
def clean_price_column(df):
    # Limpia la columna price, unifica divisas y rescata valores nulos.

    # Si existen dolares, los pasa a euros. Dólares a euros (19/02/2026: 0.94€)
    mask_dolares = df["price"].astype(str).str.contains("$", regex=False)
    precios_en_dolares = (
        df.loc[mask_dolares, "price"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    df.loc[mask_dolares, "price"] = (
        pd.to_numeric(precios_en_dolares, errors="coerce") * 0.94
    )

    # Limpieza de símbolos si los hay
    df["price"] = (
        df["price"]
        .astype(str)
        .str.replace("€", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", "", regex=False)
    )

    # Seguimos con la limpieza de datos
    df["price"] = df["price"].str.strip()
    df["price"] = pd.to_numeric(df["price"], errors="coerce")

    # Rescate dentro de description usando la funcion de utils
    df["price"] = df.apply(rescate_desc_precio, axis=1)

    # Limpieza final de seguridad tras el rescate, no nos interesan precios de menos de 30.000€ ya que podrían ser garajes, trasteros... traspapelados o casas en ruinas
    df["price"] = np.where(df["price"] <= 30000, np.nan, df["price"])
    df["price"] = df["price"].astype("Int64")

    return df


def format_list_columns(df):
    # Convierte los strings de las columnas de features en verdaderas listas.
    df["features"] = df["features"].apply(corregirLista)
    df["info_features"] = df["info_features"].apply(corregirInfo_features)
    return df


def select_final_columns(df):
    # Filtra el DataFrame para quedarse solo con las columnas finales deseadas.
    col = [
        "id",
        "neighborhood",
        "mt_sq",
        "price",
        "bedroom",
        "bathroom",
        "condition",
        "property_type",
        "lift",
        "height",
        "num_floor",
        "year_construction",
        "habitability",
    ]

    # Verificamos que las columnas existan en df antes de filtrar
    columnas_existentes = [c for c in col if c in df.columns]

    return df[columnas_existentes]
