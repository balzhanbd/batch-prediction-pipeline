import logging
import sqlite3
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "db" / "predictions.db"
MODEL_PATH = BASE_DIR / "models" / "model.pkl"
LOG_PATH = BASE_DIR / "logs" / "batch.log"

LOG_PATH.parent.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler(LOG_PATH), logging.StreamHandler()],
)

# Берём только строки, у которых ещё нет предсказания
SELECT_NEW_ROWS = """
SELECT i.*
FROM input_data AS i
LEFT JOIN predictions AS p ON i.id = p.id
WHERE p.id IS NULL;
"""

INSERT_PREDICTION = """
INSERT INTO predictions (id, prediction, prediction_timestamp)
VALUES (?, ?, ?);
"""


def run_batch():
    logging.info("Запуск batch prediction")

    # 1. Подключаемся к базе
    conn = sqlite3.connect(DB_PATH)

    try:
        # 2. Читаем новые данные
        df = pd.read_sql_query(SELECT_NEW_ROWS, conn)
        if df.empty:
            logging.info("Новых строк нет, предсказывать нечего")
            return

        logging.info(f"Найдено новых строк: {len(df)}")

        # 3. Загружаем модель
        model = joblib.load(MODEL_PATH)

        # 4. Предсказываем (id в модель не передаём)
        ids = df["id"]
        X = df.drop(columns=["id"])
        preds = model.predict(X)

        # 5. Пишем результаты в predictions
        timestamp = datetime.now().isoformat(timespec="seconds")
        rows = [(int(i), int(p), timestamp) for i, p in zip(ids, preds)]
        conn.executemany(INSERT_PREDICTION, rows)
        conn.commit()

        churn_count = int(preds.sum())
        logging.info(
            f"Записано предсказаний: {len(rows)} "
            f"(churn=1: {churn_count}, churn=0: {len(rows) - churn_count})"
        )

    except Exception as e:
        logging.exception(f"Ошибка во время batch prediction: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    run_batch()