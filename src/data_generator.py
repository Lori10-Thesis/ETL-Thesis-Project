import pandas as pd
import random
from datetime import datetime


def generate_raw_data(path: str, n: int = 1000):
    """
    Generiert n synthetische Transaktionsdatensätze mit gezielt eingebauten Fehlern:
    - ~5%  NULL-Werte in 'id'           → KPI 1 (Vollständigkeit)
    - ~5%  "INVALID" in 'amount'        → KPI 2 (Typkorrektheit)
    - ~5%  falsches Datumsformat        → KPI 2 (Typkorrektheit / Datumsformat)
    - ~5%  Duplikate (via concat)       → KPI 4 (Duplikate)
    """
    data = []
    for i in range(n):
        record = {
            "id":               i if random.random() > 0.05 else None,
            "customer_id":      random.randint(1, 100),
            "amount":           random.uniform(10, 500),
            "transaction_date": datetime.now().strftime("%Y-%m-%d")
        }
        # Inkonsistenter Datentyp in 'amount'
        if random.random() < 0.05:
            record["amount"] = "INVALID"

        # Fehlerhaftes Datumsformat
        if random.random() < 0.05:
            record["transaction_date"] = "31-12-2024"

        data.append(record)

    df = pd.DataFrame(data)

    # Duplikate erzeugen (~5% der Datensätze doppelt)
    df = pd.concat([df, df.sample(frac=0.05)], ignore_index=True)

    df.to_csv(path, index=False)


def generate_schema_deviated_data(path: str, n: int = 100):
    """
    Generiert einen zweiten Ladezyklus mit abweichendem Schema.
    'transaction_date' wird in 'date' umbenannt, 'currency' neu hinzugefügt.
    Dient ausschließlich der Demonstration von KPI 3 (Schema-Konsistenz).
    """
    data = []
    for i in range(n):
        record = {
            "id":          i,
            "customer_id": random.randint(1, 100),
            "amount":      random.uniform(10, 500),
            "date":        datetime.now().strftime("%Y-%m-%d"),  # umbenannt
            "currency":    "EUR"                                  # neu
        }
        data.append(record)

    df = pd.DataFrame(data)
    df.to_csv(path, index=False)