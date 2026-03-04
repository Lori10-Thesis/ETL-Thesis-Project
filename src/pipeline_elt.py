import pandas as pd
from storage import store_json
from validator import DataValidator


def run_elt_pipeline(raw_path, lake_path):
    """
    ELT-Pipeline: Validierung NACH der Persistierung (POST_LOAD).
    Rohdaten – inklusive fehlerhafter Datensätze – werden zuerst gespeichert.
    Fehler werden erst im Analyse-Schritt erkannt, sind aber bereits persistiert.
    """
    df = pd.read_csv(raw_path)

    # Speicherung OHNE vorherige Validierung → auch fehlerhafte Daten landen im Lake
    store_json(df, lake_path)

    validator = DataValidator()

    # Validierung POST_LOAD: Fehler werden erkannt nachdem Daten gespeichert wurden.
    # 'persistiert' wird im Error-Log als True gesetzt (Phase == POST_LOAD).
    cleaned_df = validator.validate(df, phase="POST_LOAD", pipeline="ELT")

    return cleaned_df, validator.get_error_log()