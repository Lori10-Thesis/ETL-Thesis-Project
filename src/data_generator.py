import pandas as pd
import random
from datetime import datetime

def generate_raw_data(path: str, n: int = 1000):
    data = []

    for i in range(n):
        record = {
            "id": i if random.random() > 0.05 else None,  # fehlende Werte
            "customer_id": random.randint(1, 100),
            "amount": random.uniform(10, 500),
            "transaction_date": datetime.now().strftime("%Y-%m-%d")
        }

        # inkonsistenter Datentyp
        if random.random() < 0.05:
            record["amount"] = "INVALID"

        # Datumsformatfehler
        if random.random() < 0.05:
            record["transaction_date"] = "31-12-2024"

        data.append(record)

    df = pd.DataFrame(data)

    # Duplikate erzeugen
    df = pd.concat([df, df.sample(frac=0.05)])

    df.to_csv(path, index=False)