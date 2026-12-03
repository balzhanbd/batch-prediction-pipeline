import argparse
import logging
import time

import schedule

from batch_predict import run_batch


def safe_run():
    # Если один запуск упадёт, планировщик не должен остановиться
    try:
        run_batch()
    except Exception:
        logging.exception("Batch упал, жду следующего запуска")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--minutes", type=int, default=5, help="интервал запуска в минутах")
    args = parser.parse_args()

    logging.info(f"Планировщик запущен: batch каждые {args.minutes} мин. Остановить: Ctrl+C")

    safe_run()  # первый запуск сразу, не ждём 5 минут
    schedule.every(args.minutes).minutes.do(safe_run)

    while True:
        schedule.run_pending()
        time.sleep(1)