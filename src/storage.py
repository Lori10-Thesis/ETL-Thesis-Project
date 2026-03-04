import json
import pandas as pd


def store_json(df, path):
    df.to_json(path, orient="records", indent=2)


def load_json(path):
    return pd.read_json(path)


def store_error_log(errors: list, path: str):
    """
    Persistiert den Error-Log als CSV-Datei.
    Dies ist selbst ein Akt der Nachvollziehbarkeit (UF4):
    Fehler werden nicht nur im RAM gehalten, sondern als auditierbare Datei gespeichert.
    """
    if not errors:
        print("Kein Fehler-Log zu speichern.")
        return
    df = pd.DataFrame(errors)
    df.to_csv(path, index=False)