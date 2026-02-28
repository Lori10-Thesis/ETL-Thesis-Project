import pandas as pd
from storage import store_json
from validator import DataValidator

def run_elt_pipeline(raw_path, lake_path):
    df = pd.read_csv(raw_path)

    # Speicherung OHNE Validierung
    store_json(df, lake_path)

    # Validierung erst im Analyse-Schritt
    validator = DataValidator()
    cleaned_df = validator.validate(df)

    return cleaned_df, validator.get_error_log()