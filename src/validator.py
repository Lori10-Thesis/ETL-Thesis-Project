import pandas as pd
from datetime import datetime

class DataValidator:

    def __init__(self):
        self.error_log = []

    def validate(self, df: pd.DataFrame) -> pd.DataFrame:
        cleaned_df = df.copy()

        # Fehlende Werte
        missing_mask = cleaned_df.isnull().any(axis=1)
        self._log_errors(cleaned_df[missing_mask], "Missing Values")
        cleaned_df = cleaned_df[~missing_mask]

        # Duplikate
        duplicate_mask = cleaned_df.duplicated()
        self._log_errors(cleaned_df[duplicate_mask], "Duplicate")
        cleaned_df = cleaned_df[~duplicate_mask]

        # Typprüfung amount
        type_mask = pd.to_numeric(cleaned_df["amount"], errors="coerce").isnull()
        self._log_errors(cleaned_df[type_mask], "Type Error")
        cleaned_df = cleaned_df[~type_mask]

        # Datumsformat
        def valid_date(x):
            try:
                datetime.strptime(x, "%Y-%m-%d")
                return True
            except:
                return False

        date_mask = ~cleaned_df["transaction_date"].apply(valid_date)
        self._log_errors(cleaned_df[date_mask], "Date Format Error")
        cleaned_df = cleaned_df[~date_mask]

        return cleaned_df

    def _log_errors(self, df_errors, error_type):
        for _, row in df_errors.iterrows():
            self.error_log.append({
                "error_type": error_type,
                "record": row.to_dict()
            })

    def get_error_log(self):
        return self.error_log