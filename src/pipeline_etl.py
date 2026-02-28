import pandas as pd
from storage import store_json
from validator import DataValidator

def run_etl_pipeline(raw_path, lake_path):
    df = pd.read_csv(raw_path)

    validator = DataValidator()
    cleaned_df = validator.validate(df)

    # Speicherung NUR bereinigter Daten
    store_json(cleaned_df, lake_path)

    return cleaned_df, validator.get_error_log()