import pandas as pd
from sqlalchemy import create_engine

def create_database(file):
    df = pd.read_csv(file)

    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]

    # 🔥 Fix date columns
    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce")

    engine = create_engine("sqlite:///data.db")
    df.to_sql("data", engine, if_exists="replace", index=False)

    return engine, df