import json

def store_json(df, path):
    df.to_json(path, orient="records", indent=2)

def load_json(path):
    import pandas as pd
    return pd.read_json(path)