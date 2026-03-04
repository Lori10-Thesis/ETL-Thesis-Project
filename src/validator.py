import pandas as pd
from datetime import datetime

# Referenzschema – fest definiert, dient als Prüfgrundlage für KPI 3
REFERENCE_SCHEMA = {"id", "customer_id", "amount", "transaction_date"}


class DataValidator:
    def __init__(self):
        self.error_log = []

    def validate(self, df: pd.DataFrame, phase: str, pipeline: str) -> pd.DataFrame:
        """
        Validiert den DataFrame und protokolliert Fehler mit Metadaten.

        phase:    'PRE_LOAD' oder 'POST_LOAD' – wann die Validierung stattfindet
        pipeline: 'ETL' oder 'ELT' – welche Pipeline-Variante genutzt wird
        """
        cleaned_df = df.copy()

        # --- KPI 3: Schema-Konsistenz ---
        # Prüft ob der DataFrame genau die erwarteten Spalten enthält.
        # Abweichungen deuten auf Integrationsfehler oder Quelländerungen hin.
        actual_columns = set(cleaned_df.columns)
        missing_cols = REFERENCE_SCHEMA - actual_columns
        extra_cols = actual_columns - REFERENCE_SCHEMA

        for col in missing_cols:
            self._log_error(
                datensatz_id="N/A",
                fehlertyp="SCHEMA_ABWEICHUNG",
                betroffenes_feld=col,
                phase=phase,
                pipeline=pipeline,
                persistiert=(phase == "POST_LOAD"),
                hinweis="Fehlende Spalte im Ladezyklus"
            )

        for col in extra_cols:
            self._log_error(
                datensatz_id="N/A",
                fehlertyp="SCHEMA_ABWEICHUNG",
                betroffenes_feld=col,
                phase=phase,
                pipeline=pipeline,
                persistiert=(phase == "POST_LOAD"),
                hinweis="Unerwartete Spalte im Ladezyklus"
            )

        # --- KPI 1: Vollständigkeit – fehlende Werte in Pflichtfeldern ---
        # NULL-Werte in beliebigem Pflichtfeld gelten als unvollständiger Datensatz.
        missing_mask = cleaned_df.isnull().any(axis=1)
        for _, row in cleaned_df[missing_mask].iterrows():
            null_fields = [col for col in cleaned_df.columns if pd.isnull(row[col])]
            self._log_error(
                datensatz_id=row.get("id", "N/A"),
                fehlertyp="NULL_WERT",
                betroffenes_feld=", ".join(null_fields),
                phase=phase,
                pipeline=pipeline,
                persistiert=(phase == "POST_LOAD")
            )
        cleaned_df = cleaned_df[~missing_mask]

        # --- KPI 4: Duplikate – doppelte Primärschlüssel ---
        # Datensätze mit identischer 'id' verletzen die Primärschlüsselbedingung.
        duplicate_mask = cleaned_df.duplicated(subset=["id"], keep="first")
        for _, row in cleaned_df[duplicate_mask].iterrows():
            self._log_error(
                datensatz_id=row.get("id", "N/A"),
                fehlertyp="DUPLIKAT",
                betroffenes_feld="id",
                phase=phase,
                pipeline=pipeline,
                persistiert=(phase == "POST_LOAD")
            )
        cleaned_df = cleaned_df[~duplicate_mask]

        # --- KPI 2: Typkorrektheit – 'amount' muss numerisch sein ---
        # Strings wie "INVALID" sind Typ-Verletzungen und ungültig für Berechnungen.
        type_mask = pd.to_numeric(cleaned_df["amount"], errors="coerce").isnull()
        for _, row in cleaned_df[type_mask].iterrows():
            self._log_error(
                datensatz_id=row.get("id", "N/A"),
                fehlertyp="TYP_VERLETZUNG",
                betroffenes_feld="amount",
                phase=phase,
                pipeline=pipeline,
                persistiert=(phase == "POST_LOAD")
            )
        cleaned_df = cleaned_df[~type_mask]

        # --- Datumsformat – 'transaction_date' muss YYYY-MM-DD sein ---
        # Abweichende Formate (z.B. DD-MM-YYYY) werden als Typ-Verletzung gewertet.
        def valid_date(x):
            try:
                datetime.strptime(x, "%Y-%m-%d")
                return True
            except:
                return False

        date_mask = ~cleaned_df["transaction_date"].apply(valid_date)
        for _, row in cleaned_df[date_mask].iterrows():
            self._log_error(
                datensatz_id=row.get("id", "N/A"),
                fehlertyp="TYP_VERLETZUNG",
                betroffenes_feld="transaction_date",
                phase=phase,
                pipeline=pipeline,
                persistiert=(phase == "POST_LOAD")
            )
        cleaned_df = cleaned_df[~date_mask]

        return cleaned_df

    def _log_error(self, datensatz_id, fehlertyp, betroffenes_feld,
                   phase, pipeline, persistiert, hinweis=""):
        """
        Zentrales Logging aller Fehler mit vollständigen KPI-Metadaten.
        'erkannt_um' dokumentiert den exakten Zeitpunkt der Erkennung (KPI 5).
        """
        self.error_log.append({
            "datensatz_id":      datensatz_id,
            "fehlertyp":         fehlertyp,
            "betroffenes_feld":  betroffenes_feld,
            "erkannt_in_phase":  phase,
            "erkannt_um":        datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f"),
            "persistiert":       persistiert,
            "pipeline_variante": pipeline,
            "hinweis":           hinweis
        })

    def get_error_log(self):
        return self.error_log