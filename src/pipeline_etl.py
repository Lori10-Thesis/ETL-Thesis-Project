import pandas as pd
from storage import store_json
from validator import DataValidator


def run_etl_pipeline(raw_path, lake_path):
    """
    ETL-Pipeline: Validierung VOR der Persistierung (PRE_LOAD).
    Nur bereinigte Datensätze werden im Data Lake gespeichert.
    Fehler werden frühzeitig erkannt – bevor sie persistiert werden.
    """
    df = pd.read_csv(raw_path)

    validator = DataValidator()

    # Validierung PRE_LOAD: Fehler werden erkannt bevor Daten gespeichert werden.
    # 'persistiert' wird im Error-Log als False gesetzt (Phase == PRE_LOAD).
    cleaned_df = validator.validate(df, phase="PRE_LOAD", pipeline="ETL")

    # Speicherung NUR bereinigter Daten → schmutzige Daten nie persistiert
    store_json(cleaned_df, lake_path)

    return cleaned_df, validator.get_error_log()