import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "telco.csv"
DB_PATH = BASE_DIR / "db" / "predictions.db"

CREATE_INPUT_DATA = """
CREATE TABLE IF NOT EXISTS input_data (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    gender           TEXT,
    SeniorCitizen    INTEGER,
    Partner          TEXT,
    Dependents       TEXT,
    tenure           INTEGER,
    PhoneService     TEXT,
    MultipleLines    TEXT,
    InternetService  TEXT,
    OnlineSecurity   TEXT,
    OnlineBackup     TEXT,
    DeviceProtection TEXT,
    TechSupport      TEXT,
    StreamingTV      TEXT,
    StreamingMovies  TEXT,
    Contract         TEXT,
    PaperlessBilling TEXT,
    PaymentMethod    TEXT,
    MonthlyCharges   REAL,
    TotalCharges     REAL
);
"""

CREATE_PREDICTIONS = """
CREATE TABLE IF NOT EXISTS predictions (
    id                   INTEGER PRIMARY KEY,
    prediction           INTEGER,
    prediction_timestamp TEXT,
    FOREIGN KEY (id) REFERENCES input_data(id)
);
"""


def main():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    # Создаём таблицы
    conn.execute(CREATE_INPUT_DATA)
    conn.execute(CREATE_PREDICTIONS)

    # Если данные уже залиты, второй раз не заливаем
    count = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    if count > 0:
        print(f"input_data уже содержит {count} строк, пропускаю загрузку")
        conn.close()
        return

    # Готовим данные: убираем customerID и целевую Churn
    df = pd.read_csv(DATA_PATH)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
    df = df.drop(columns=["customerID", "Churn"])

    # Заливаем в input_data (id проставится автоматически)
    df.to_sql("input_data", conn, if_exists="append", index=False)
    conn.commit()

    count = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    print(f"Таблицы созданы. В input_data загружено {count} строк")
    conn.close()


if __name__ == "__main__":
    main()