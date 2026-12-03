# Practice 7: Batch Prediction Pipeline

A batch ML pipeline that reads customer data from a database, predicts churn with a trained model,
writes the predictions back to the database, and runs automatically on a schedule.

**Dataset:** Telco Customer Churn (Kaggle)
**Model:** sklearn Pipeline (StandardScaler + OneHotEncoder → LogisticRegression), accuracy ≈ 0.81
**Database:** SQLite (`db/predictions.db`)
**Scheduling:** cron (every 5 minutes) and a Python scheduler (`schedule` library)

## Project structure

```
batch-prediction-pipeline/
├── data/telco.csv            # source dataset
├── models/model.pkl          # trained model (preprocessing included)
├── db/predictions.db         # SQLite database (created by init_db.py)
├── logs/                     # batch.log, cron.log
├── src/
│   ├── train_model.py        # trains and saves the model
│   ├── init_db.py            # creates tables and loads input data
│   ├── batch_predict.py      # main batch prediction script
│   ├── simulate_new_data.py  # adds new rows to input_data (simulates new customers)
│   └── scheduler.py          # Python scheduler
├── crontab.txt               # cron configuration
└── requirements.txt
```

## Database schema

**input_data**: `id` (PK) plus one column per feature: gender, SeniorCitizen, Partner, Dependents, tenure,
PhoneService, MultipleLines, InternetService, OnlineSecurity, OnlineBackup, DeviceProtection,
TechSupport, StreamingTV, StreamingMovies, Contract, PaperlessBilling, PaymentMethod,
MonthlyCharges, TotalCharges

**predictions**: `id` (PK, FK → input_data.id), `prediction` (1 = churn, 0 = no churn), `prediction_timestamp`

## How the batch script works

1. Connects to the SQLite database
2. Reads only the rows in `input_data` that have no prediction yet (`LEFT JOIN ... WHERE p.id IS NULL`)
3. Loads the trained model from `models/model.pkl`
4. Generates predictions
5. Writes `id`, `prediction` and `prediction_timestamp` into `predictions`
6. Logs every run to `logs/batch.log`

Rows that already have predictions are skipped, so scheduled runs never duplicate work.

## How to run

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python src/train_model.py      # 1. train and save the model
python src/init_db.py          # 2. create the database and load data
python src/batch_predict.py    # 3. run batch prediction once
```

## Scheduling

**Option 1: cron (macOS/Linux), every 5 minutes**
```bash
crontab crontab.txt
crontab -l         # check
crontab -r         # remove
```
On macOS, `/usr/sbin/cron` needs Full Disk Access if the project is in Desktop/Documents.

**Option 2: Python scheduler**
```bash
python src/scheduler.py --minutes 5
```

## Demo

```bash
python src/simulate_new_data.py --n 12   # new customers arrive
# wait for the next scheduled run
tail logs/batch.log
sqlite3 db/predictions.db "SELECT * FROM predictions ORDER BY id DESC LIMIT 5;"
```

Example log from cron runs:
```
2026-12-03 09:38:50 | INFO | Found new rows: 24
2026-12-03 09:38:53 | INFO | Predictions written: 24 (churn=1: 6, churn=0: 18)
2026-12-03 09:40:01 | INFO | Batch prediction started
2026-12-03 09:40:01 | INFO | No new rows, nothing to predict
2026-12-03 09:45:02 | INFO | Batch prediction started
2026-12-03 09:45:02 | INFO | No new rows, nothing to predict
```