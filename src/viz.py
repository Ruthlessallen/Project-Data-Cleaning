import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


# Calcula y dibuja los 5 barrios más caros y los 5 más baratos.
def plot_extreme_neighborhoods(df):
    precio_barrio = (
        df.groupby("neighborhood")["price"].mean().sort_values(ascending=False)
    )

    top_5_caros = precio_barrio.head(5)

    top_5_baratos = precio_barrio.tail(5).sort_values()

    # Gráfico de las viviendas caras
    plt.figure(figsize=(12, 6))
    sns.barplot(
        x=top_5_caros.index,
        y=top_5_caros.values,
        palette="Reds_r",
        hue=top_5_caros.index,
        legend=False,
    )
    plt.title("Top 5 barrios más caros de Barcelona (media de €)")
    plt.ylabel("Precio medio")
    plt.xticks(rotation=45)
    for i, valor in enumerate(top_5_caros.values):
        plt.text(i, valor + 5000, f"{valor:,.0f}€", ha="center", fontweight="bold")
    plt.show()

    # Gráfico de las viviendas baratas
    plt.figure(figsize=(12, 6))
    sns.barplot(
        x=top_5_baratos.index,
        y=top_5_baratos.values,
        palette="Blues_d",
        hue=top_5_baratos.index,
        legend=False,
    )
    plt.title("Top 5 barrios más baratos de Barcelona (media de €)", fontsize=15)
    plt.ylabel("Precio medio")
    plt.xlabel("Barrio")
    plt.xticks(rotation=45)
    for i, valor in enumerate(top_5_baratos.values):
        plt.text(i, valor + 5000, f"{valor:,.0f}€", ha="center", fontweight="bold")
    plt.show()


# Calcula y dibuja los barrios en el rango intermedio de precios.
def plot_intermediate_neighborhoods(df):
    media = df["price"].mean()
    precio_barrio = (
        df.groupby("neighborhood")["price"].mean().sort_values(ascending=False)
    )

    n_total = len(precio_barrio)
    inicio = (n_total // 2) - 5
    fin = (n_total // 2) + 5
    barrios_intermedios = precio_barrio.iloc[inicio:fin]

    plt.figure(figsize=(12, 6))
    sns.barplot(
        x=barrios_intermedios.index,
        y=barrios_intermedios.values,
        palette="viridis",
        hue=barrios_intermedios.index,
        legend=False,
    )

    plt.title(
        "Muestra de barrios en el rango intermedio de precios",
        fontsize=15,
        fontweight="bold",
    )
    plt.ylabel("Precio medio")
    plt.xlabel("Barrio")
    plt.xticks(rotation=45)

    for i, valor in enumerate(barrios_intermedios.values):
        plt.text(
            i,
            valor + 5000,
            f"{valor:,.0f}€".replace(",", "."),
            ha="center",
            fontsize=9,
            fontweight="bold",
        )

    plt.axhline(
        media,
        color="red",
        linestyle="--",
        alpha=0.6,
        label=f"Media global: {media:,.0f}€",
    )
    plt.legend()
    plt.tight_layout()
    plt.show()


# Dibuja el gráfico de rosco (estado) y el de barras (precio por estado).
def plot_housing_conditions(df_intermedio):

    counts = df_intermedio["condition"].value_counts()
    colores_dict = {
        "New housing development": "#81c784",
        "Good condition": "#64b5f6",
        "To reform": "#ffb74d",
        "Unknown": "#e0e0e0",
    }
    colores_lista = [colores_dict.get(label, "#e0e0e0") for label in counts.index]

    plt.figure(figsize=(8, 8))
    plt.pie(
        counts,
        labels=counts.index,
        autopct="%1.1f%%",
        startangle=140,
        colors=colores_lista,
        pctdistance=0.85,
        explode=[0.05] * len(counts),
    )
    centro_circulo = plt.Circle((0, 0), 0.70, fc="white")
    fig = plt.gcf()
    fig.gca().add_artist(centro_circulo)
    plt.title(
        "Estado de las viviendas (barrios de rango intermedio)",
        fontsize=15,
        fontweight="bold",
    )
    plt.show()

    media_condicion = (
        df_intermedio.groupby("condition")["price"].mean().sort_values(ascending=False)
    )
    colores_barras = [
        colores_dict.get(label, "#e0e0e0") for label in media_condicion.index
    ]

    plt.figure(figsize=(10, 6))
    sns.barplot(
        x=media_condicion.index,
        y=media_condicion.values,
        palette=colores_barras,
        hue=media_condicion.index,
        legend=False,
    )
    for i, valor in enumerate(media_condicion.values):
        plt.text(
            i,
            valor + (valor * 0.02),
            f"{valor:,.0f} €".replace(",", "."),
            ha="center",
            va="bottom",
            fontweight="bold",
            color="black",
        )
    plt.title(
        "Precio medio según estado (excluyendo barrios extremos)", fontsize=14, pad=20
    )
    plt.ylabel("Precio (€)")
    plt.ylim(0, max(media_condicion.values) * 1.15)
    plt.show()


# Dibuja el scatterplot general del precio vs superficie.
def plot_price_vs_surface(df):
    df_zoom = df[(df["mt_sq"] < 300) & (df["price"] < 1500000)].copy()

    colores_dict = {
        "New housing development": "#81c784",
        "Good condition": "#64b5f6",
        "To reform": "#ffb74d",
        "Unknown": "#e0e0e0",
    }

    plt.figure(figsize=(14, 8))
    sns.scatterplot(
        data=df_zoom,
        x="mt_sq",
        y="price",
        hue="condition",
        palette=colores_dict,
        s=20,
        alpha=0.4,
        edgecolor=None,
    )
    sns.regplot(
        data=df_zoom,
        x="mt_sq",
        y="price",
        scatter=False,
        color="black",
        line_kws={"color": "black", "lw": 2, "ls": "--"},
    )

    plt.xticks(range(0, 301, 25))
    plt.yticks(
        range(0, 1500001, 100000),
        [f"{x:,.0f}€".replace(",", ".") for x in range(0, 1500001, 100000)],
    )
    plt.title("Análisis detallado: relación precio vs superficie", fontsize=16, pad=20)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.xlabel("Superficie (m²)", fontsize=12)
    plt.ylabel("Precio total (€)", fontsize=12)
    plt.show()


# Dibuja el scatterplot general del precio vs superficie.
def plot_price_vs_surface_good_condition(df):
    df_zoom = df[(df["mt_sq"] < 300) & (df["price"] < 1500000)].copy()

    colores_dict = {
        "Good condition": "#64b5f6",
    }

    plt.figure(figsize=(14, 8))
    sns.scatterplot(
        data=df_zoom,
        x="mt_sq",
        y="price",
        hue="condition",
        palette=colores_dict,
        s=20,
        alpha=0.4,
        edgecolor=None,
    )
    sns.regplot(
        data=df_zoom,
        x="mt_sq",
        y="price",
        scatter=False,
        color="black",
        line_kws={"color": "black", "lw": 2, "ls": "--"},
    )

    plt.xticks(range(0, 301, 25))
    plt.yticks(
        range(0, 1500001, 100000),
        [f"{x:,.0f}€".replace(",", ".") for x in range(0, 1500001, 100000)],
    )
    plt.title("Análisis detallado: relación precio vs Ssuperficie", fontsize=16, pad=20)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.xlabel("Superficie (m²)", fontsize=12)
    plt.ylabel("Precio total (€)", fontsize=12)
    plt.show()


# Dibuja el análisis de conflictividad, posesión y discrepancias técnicas.
def plot_occupation_analysis(df):

    conteo_ocup_f = (
        df[df["habitability"] == "Occupied/without certificate"]
        .groupby("neighborhood")
        .size()
    )
    conteo_total_f = df.groupby("neighborhood").size()
    df_plot = pd.DataFrame({"Ocupadas": conteo_ocup_f, "Total": conteo_total_f}).fillna(
        0
    )
    df_plot["Porcentaje"] = (df_plot["Ocupadas"] / df_plot["Total"]) * 100
    df_plot = df_plot.sort_values(by="Ocupadas", ascending=False).head(5)

    fig, ax1 = plt.subplots(figsize=(12, 7))
    sns.barplot(
        x=df_plot.index,
        y=df_plot["Total"],
        color="lightgrey",
        alpha=0.5,
        label="Total anuncios",
        ax=ax1,
    )
    sns.barplot(
        x=df_plot.index,
        y=df_plot["Ocupadas"],
        color="#e57373",
        label="Cantidad ocupadas",
        ax=ax1,
    )
    ax1.set_ylabel("Cantidad de inmuebles", fontsize=12)
    ax1.set_title(
        "Distribución de carga inmobiliaria y ocupación por barrio", fontsize=14, pad=20
    )
    ax1.legend(loc="upper left")

    ax2 = ax1.twinx()
    sns.lineplot(
        x=df_plot.index,
        y=df_plot["Porcentaje"],
        color="darkred",
        marker="o",
        ax=ax2,
        label="% Ocupación",
    )
    ax2.set_ylabel("Porcentaje (%)", color="darkred")
    for i, (cant, porc) in enumerate(zip(df_plot["Ocupadas"], df_plot["Porcentaje"])):
        ax1.text(i, cant + 1, f"{int(cant)}", ha="center", fontweight="bold")
        ax2.text(
            i,
            porc + 0.5,
            f"{porc:.1f}%",
            ha="center",
            color="darkred",
            fontweight="bold",
        )
    plt.xticks(rotation=15)
    plt.show()

    precio_habitabilidad = df.groupby("habitability")["price"].mean().sort_values()
    plt.figure(figsize=(10, 6))
    colores_hab = {
        "Available": "#81c784",
        "Rented": "#64b5f6",
        "Occupied/without certificate": "#ffb74d",
    }
    palette_hab = [colores_hab.get(x, "#e0e0e0") for x in precio_habitabilidad.index]
    sns.barplot(
        x=precio_habitabilidad.index,
        y=precio_habitabilidad.values,
        palette=palette_hab,
        hue=precio_habitabilidad.index,
        legend=False,
    )
    for i, valor in enumerate(precio_habitabilidad.values):
        plt.text(
            i,
            valor + (valor * 0.02),
            f"{valor:,.0f} €".replace(",", "."),
            ha="center",
            fontweight="bold",
        )
    plt.title("Diferencial de precio medio según estado de posesión", fontsize=14)
    plt.ylabel("Precio medio (€)")
    plt.show()


# Dibuja el boxplot de las mejores viviendas inmobiliarias destacadas con estrellas.
def plot_jewels_boxplot(df_box, top_5):
    plt.figure(figsize=(14, 8))
    barrios_top = top_5["neighborhood"].tolist()

    sns.boxplot(
        data=df_box,
        x="price_m2",
        y="neighborhood",
        order=barrios_top,
        palette="Pastel2",
        hue="neighborhood",
        legend=False,
    )

    for i, barrio in enumerate(barrios_top):
        precio_joya = top_5[top_5["neighborhood"] == barrio]["price_m2"].values[0]
        plt.scatter(
            precio_joya,
            i,
            color="red",
            marker="*",
            s=350,
            edgecolors="black",
            label="Vivienda seleccionada" if i == 0 else "",
        )

    plt.title(
        "Posicionamiento de mejores viviendas frente a la distribución de su barrio",
        fontsize=16,
        pad=20,
    )
    plt.xlabel("Precio por metro cuadrado (€/m²)", fontsize=12)
    plt.ylabel("Barrio seleccionado", fontsize=12)
    plt.grid(axis="x", linestyle="--", alpha=0.3)
    plt.legend()
    plt.show()


# Dibuja el scatterplot de precio vs superficie para barrios intermedios en buen estado.
def plot_intermediate_price_vs_surface(df):
    m2_ranking = (
        df.groupby("neighborhood")["price_m2"].median().sort_values(ascending=False)
    )
    excluir_barrios = (
        m2_ranking.head(5).index.tolist() + m2_ranking.tail(5).index.tolist()
    )

    df_intermedio_good = df[
        (~df["neighborhood"].isin(excluir_barrios))
        & (df["condition"] == "Good condition")
    ].copy()

    df_zoom_intermedio = df_intermedio_good[
        (df_intermedio_good["mt_sq"] < 300) & (df_intermedio_good["price"] < 1500000)
    ]

    plt.figure(figsize=(14, 8))
    sns.scatterplot(
        data=df_zoom_intermedio,
        x="mt_sq",
        y="price",
        color="#64b5f6",
        s=30,
        alpha=0.5,
        edgecolor="w",
        linewidth=0.5,
    )
    sns.regplot(
        data=df_zoom_intermedio,
        x="mt_sq",
        y="price",
        scatter=False,
        line_kws={"color": "darkblue", "lw": 3, "ls": "-"},
        label="Tendencia mercado intermedio",
    )

    plt.xticks(range(0, 301, 25))
    plt.yticks(
        range(0, 1500001, 100000),
        [f"{x:,.0f}€".replace(",", ".") for x in range(0, 1500001, 100000)],
    )
    plt.title(
        'Mercado residencial estándar: precio vs superficie\n(barrios intermedios - Solo "Good Condition")',
        fontsize=16,
        pad=20,
    )
    plt.xlabel("Superficie (m²)", fontsize=12)
    plt.ylabel("Precio total (€)", fontsize=12)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend()
    plt.show()

    print(f"Análisis realizado sobre {len(df_intermedio_good)} inmuebles.")
    print(
        f"Precio medio m² en este segmento: {df_intermedio_good['price_m2'].mean():,.2f} €/m²".replace(
            ",", "X"
        )
        .replace(".", ",")
        .replace("X", ".")
    )


# Muestra la gráfica de discrepancias y la tabla de pisos sospechosos (mentiras inmobiliarias como poner en buena condición una vivienda realmente ocupada).
def analyze_discrepancies(df):
    incoherencias = df[
        (df["habitability"] == "Occupied/without certificate")
        & (df["condition"].isin(["Good condition", "New housing development"]))
    ]
    distribucion_incoherencias = incoherencias["neighborhood"].value_counts().head(5)

    plt.figure(figsize=(10, 5))
    sns.barplot(
        x=distribucion_incoherencias.values,
        y=distribucion_incoherencias.index,
        palette="flare",
        hue=distribucion_incoherencias.index,
        legend=False,
    )
    plt.title(
        'Top 5 barrios con discrepancias: "Buen Estado" vs "Sin Posesión"', fontsize=14
    )
    plt.xlabel("Número de casos detectados")
    plt.show()

    print(f"\n TOTAL DISCREPANCIAS DETECTADAS: {len(incoherencias)}")
    print("-" * 60)
    for i, (idx, fila) in enumerate(
        incoherencias[["id", "neighborhood", "price", "condition"]].head(5).iterrows(),
        1,
    ):
        print(
            f"{i}. ID: {int(fila['id'])} | Barrio: {fila['neighborhood']:20} | Precio: {fila['price']:,}€"
        )
        print(f"    Estado declarado: {fila['condition']}")
