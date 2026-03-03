from src.io import load_raw_data, save_processed_data
from src.cleaning import (
    standardize_column_names,
    clean_id_column,
    clean_title_column,
    clean_neighborhood_column,
    clean_price_column,
    format_list_columns,
    select_final_columns,
)
from src.features import (
    create_property_type_feature,
    create_sqm_feature,
    create_bathroom_feature,
    create_bedroom_feature,
    create_year_construction_feature,
    create_lift_feature,
    create_condition_feature,
    create_floor_features,
    create_habitability_feature,
)


def main():
    print("Iniciando pipeline de procesamiento de datos...")

    # Carga
    df = load_raw_data()

    # Limpieza
    df = standardize_column_names(df)
    df = clean_id_column(df)
    df = clean_title_column(df)
    df = clean_neighborhood_column(df)
    df = clean_price_column(df)
    df = format_list_columns(df)

    # Features
    df = create_property_type_feature(df)
    df = create_sqm_feature(df)
    df = create_bathroom_feature(df)
    df = create_bedroom_feature(df)
    df = create_year_construction_feature(df)
    df = create_lift_feature(df)
    df = create_condition_feature(df)
    df = create_floor_features(df)
    df = create_habitability_feature(df)

    # Creacion de dataset limpio
    df_final = select_final_columns(df)
    save_processed_data(df_final)

    print("RESUMEN DEL DATASET FINAL")
    print("=" * 40)
    print(f"Total de registros limpios: {len(df_final)}\n")

    print("--- Valores Nulos Restantes ---")
    print(df_final.isnull().sum())

    print("\n--- Estadísticas del Precio ---")
    print(df_final["price"].describe())

    print("\n--- Tipos de Datos ---")
    print(df_final.dtypes)


if __name__ == "__main__":
    main()
