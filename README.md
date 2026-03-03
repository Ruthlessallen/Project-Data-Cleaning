1. Objetivo:
   Búsqueda de viviendas en la ciuda de Barcelona bajo un filtro que muchas veces suele fallar en idealista: encontrar viviendas con buena condición y metro cuadrado/€ que no tenga nuda propiedad
   así como poder filtrar por condición (muchas veces ponen buena condición y es un piso que está ocupado, con lo que no pueden saber a ciencia cierta si esta en buen estado), si tiene ascensor y si no
   tiene, no escoger sotanos ni bajos y máximo hasta la 2a planta (pensado exclusivamente para el futuro y la vejez), además de excluisón de barrios donde más % de ocupación hay y, por tanto, de conflictividad,
   además de la exclusión de barrios excesivamente caros o barrios muy baratos. La idea es encontrar un rango de viviendas en un barrio tranquilo, buena condición, accesible, y con el mejor metro cuadrado/€.

2. Dataset.
   Dataset utilizado:
   https://www.kaggle.com/datasets/victorianomh/idealista-barcelona-raw-scraped-data
   Este dataset ha sido ensuciado intencionadamente en un 18% para prácticas educativas.

Nº de filas: 10390
Nº de columnas: 7
Variables clave: id, title, neighborhood, price, info_features, features, description

3. Preguntas
   1. ¿Es posible identificar viviendas mediante un algoritmo que excluya por criterios de confort especializados (a través de la descripción)?
   2. ¿Hasta qué punto vale la pena comprar una vivienda de segunda mano pero reformada en vez de una a reformar? ¿Varía mucho en precio?
   3. ¿Existen agentes inmobiliarios que camuflan el estado de vivienda con una buena condición a pesar de estar ocupada?
   4. ¿Hay un rango de viviendas que estén por debajo de 200.000€ sin que sea excesivamente pequeña?

4. Data issues & fixes.
   El dataset disponía de bastantes celdas con valores nulos, 0, vacíos... Pero disponía en varias columnas los mismos datos o incluso datos más refinados.
   1. Metros: búsqueda de metros útiles en la columna features, si no, usaba los construidos. Si en dicha columna no estaba, se procedió a su búsqueda en info_features, y si tampoco estaba, se buscaaba en la descripción.
   2. Barrios: Búsqueda del barrio en la columna neighborhood, si no, en la columna title, filtrando para que no cogiera una calle: solo nos centramos en los barrios. Para ellos creamos un top 50 barrios de Barcelona basado en la columna de neighborhood
   3. Al igual que los metros, la cantidad de habitaciones, baños, planta, año, y si tiene ascensor se busca primero en la columa de features, si no en info_features, y finalmente en la descripción.
   4. Estado de la vivienda: Buscamos cómo está la vivienda en la columna de features, si no, nos dirigimos a la descripción.
   5. Habitabilidad: En ninguna columna aparece este filtro, es por eso que lo buscamos directamente en descripción a través de palabras clave y vemos 3 tipos: disponible, alquilado, ocupado.

5. Pipeline
   data/raw/ (CSV dirty_data.csv) → Limpieza de datos, creación de columnas con datos rescatados →
   data/processed/ (CSV clan_data.csv) →
   Features (Cálculo de €/m2, lógica de confort y detección de inconsistencias) →
   Visualización (Análisis de barrios y detección de viviendas joya).

6. Hallazgos:
   1. El primer hallazgo es que no hay tanta diferencia en precios medios de comprarse una casa de segunda mano pero reformada y una casa de nueva construcción, a diferencia de una casa a reformar.
   2. Podemos encontrar viviendas por menos de 200.000€ de más de 50 m2 en buenas condiciones.
   3. En muchas ocasiones las inmobiliarias van a querer venderte una vivienda ocupada con una condición de buen estado

7. Estructura del proyecto:
   Proyecto Limpieza de Idealista BCN 2024/
   │
   ├── data/
   │ ├── raw/
   │ │ └── dirty_data.csv
   │ │ └── raw_data.csv
   │ └── processed/
   │ └── clean_data.csv
   │  
   ├── notebooks/
   │ └── eda.ipynb
   │  
   ├── src/
   │ ├── cleaning.py
   │ ├── features.py
   │ ├── io.py
   │ ├── utils.py
   │ └── viz.py
   │
   ├── main.py
   ├── requirements.txt
   └── README.md
   1. Tenemos en src: cleaning (limpieza de datos), features (funciones para sacar datos interesantes), io (entrada y salida de csv), utils (herramientas usadas), viz (graficos)
   2. Main: ejecuta el codigo y crea el csv limpio.
   3. Notebooks: eda y analisis más detallado.

8. Ejecución:
   1. pip install -r requirements.txt
   2. Ejecutar pipeline: main.py
   3. Ejecutar eda.ipynb.

Este proyecto forma parte de un proyecto evaluativo del máster de Data Science & IA de Evolve.
