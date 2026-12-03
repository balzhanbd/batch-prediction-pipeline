import argparse
import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "telco.csv"
DB_PATH = BASE_DIR / "db" / "predictions.db"


def add_new_rows(n: int):
    df = pd.read_csv(DATA_PATH)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
    df = df.drop(columns=["customerID", "Churn"])

    # Берём n случайных клиентов как «новые данные»
    new_rows = df.sample(n=n)

    conn = sqlite3.connect(DB_PATH)
    new_rows.to_sql("input_data", conn, if_exists="append", index=False)
    conn.commit()
    total = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    conn.close()

    print(f"Добавлено {n} новых строк. Всего в input_data: {total}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=20, help="сколько строк добавить")
    args = parser.parse_args()
    add_new_rows(args.n)