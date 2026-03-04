import os
from data_generator import generate_raw_data, generate_schema_deviated_data
from pipeline_elt import run_elt_pipeline
from pipeline_etl import run_etl_pipeline
from analyzer import compare_pipelines
from storage import store_error_log

# === Dynamische Pfadermittlung ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

RAW_PATH          = os.path.join(DATA_DIR, "raw_input.csv")
RAW_SCHEMA_PATH   = os.path.join(DATA_DIR, "raw_schema_deviated.csv")  # KPI 3
ELT_LAKE_PATH     = os.path.join(DATA_DIR, "lake_elt.json")
ETL_LAKE_PATH     = os.path.join(DATA_DIR, "lake_etl.json")
ERROR_LOG_PATH    = os.path.join(DATA_DIR, "error_log.csv")

print("Data directory:", DATA_DIR)


def main():
    # --- Schritt 1: Rohdaten generieren ---
    print("\n1) Generating raw data...")
    generate_raw_data(RAW_PATH, n=1000)

    # --- Schritt 2: Schema-abweichenden Datensatz generieren (KPI 3) ---
    # Simuliert einen zweiten Ladezyklus mit verändertem Quellschema.
    # Dient ausschließlich der Demonstration von Schema-Konsistenz-Prüfung.
    print("2) Generating schema-deviated data (KPI 3 demo)...")
    generate_schema_deviated_data(RAW_SCHEMA_PATH, n=100)

    # --- Schritt 3: ELT-Pipeline ---
    # Validierung POST_LOAD: Fehler persistiert, danach erkannt
    print("3) Running ELT pipeline...")
    cleaned_elt, errors_elt = run_elt_pipeline(RAW_PATH, ELT_LAKE_PATH)

    # Schema-Abweichung im ELT-Kontext demonstrieren
    _, errors_elt_schema = run_elt_pipeline(RAW_SCHEMA_PATH,
                                            os.path.join(DATA_DIR, "lake_elt_schema.json"))
    errors_elt = errors_elt + errors_elt_schema

    # --- Schritt 4: ETL-Pipeline ---
    # Validierung PRE_LOAD: Fehler erkannt, nie persistiert
    print("4) Running ETL pipeline...")
    cleaned_etl, errors_etl = run_etl_pipeline(RAW_PATH, ETL_LAKE_PATH)

    # Schema-Abweichung im ETL-Kontext demonstrieren
    _, errors_etl_schema = run_etl_pipeline(RAW_SCHEMA_PATH,
                                            os.path.join(DATA_DIR, "lake_etl_schema.json"))
    errors_etl = errors_etl + errors_etl_schema

    # --- Schritt 5: Error-Log persistieren (UF4: Nachvollziehbarkeit) ---
    print("5) Storing error log...")
    all_errors = errors_elt + errors_etl
    store_error_log(all_errors, ERROR_LOG_PATH)
    print(f"   → {len(all_errors)} Fehlereinträge gespeichert in: {ERROR_LOG_PATH}")

    # --- Schritt 6: KPI-Vergleich ---
    print("6) Comparing pipelines...")
    comparison = compare_pipelines(
        errors_elt,
        errors_etl,
        raw_size=1000,
        elt_size=len(cleaned_elt),
        etl_size=len(cleaned_etl)
    )

    print("\n--- COMPARISON RESULTS ---")
    for key, value in comparison.items():
        print(f"  {key}: {value}")

    print("\nFinished successfully.")


if __name__ == "__main__":
    main()