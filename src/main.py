import os
from data_generator import generate_raw_data
from pipeline_elt import run_elt_pipeline
from pipeline_etl import run_etl_pipeline
from analyzer import compare_pipelines

# === Dynamische Pfadermittlung ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

# Sicherstellen, dass der Ordner existiert
os.makedirs(DATA_DIR, exist_ok=True)

RAW_PATH = os.path.join(DATA_DIR, "raw_input.csv")
ELT_LAKE_PATH = os.path.join(DATA_DIR, "lake_elt.json")
ETL_LAKE_PATH = os.path.join(DATA_DIR, "lake_etl.json")

os.makedirs(DATA_DIR, exist_ok=True)
print("Data directory:", DATA_DIR)

def main():

    print("1) Generating raw data...")
    generate_raw_data(RAW_PATH, n=1000)

    print("2) Running ELT pipeline...")
    cleaned_elt, errors_elt = run_elt_pipeline(RAW_PATH, ELT_LAKE_PATH)

    print("3) Running ETL pipeline...")
    cleaned_etl, errors_etl = run_etl_pipeline(RAW_PATH, ETL_LAKE_PATH)

    comparison = compare_pipelines(
        errors_elt,
        errors_etl,
        raw_size=1000,
        elt_size=len(cleaned_elt),
        etl_size=len(cleaned_etl)
    )

    print("\n--- COMPARISON RESULTS ---")
    for key, value in comparison.items():
        print(f"{key}: {value}")

    print("\nFinished successfully.")

if __name__ == "__main__":
    main()