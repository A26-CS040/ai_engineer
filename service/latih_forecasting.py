"""Melatih dan menyimpan model terbaik Phase 4 (Random Forest + log1p) ke models/forecasting_berat.joblib."""
import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

ROOT = Path(__file__).resolve().parent.parent
TRAIN_CSV = ROOT / "dataset" / "dummy_3y_ae_feature_engineering" / "fitur_harian_train.csv"
TEST_CSV = ROOT / "dataset" / "dummy_3y_ae_feature_engineering" / "fitur_harian_test.csv"
MODEL_PATH = ROOT / "models" / "forecasting_berat.joblib"

TARGET = "total_berat"
FITUR = [
    "is_akhir_pekan",
    "bulan",
    "hari_dalam_bulan",
    "minggu_ke",
    "is_akhir_tahun",
    "harga_emas_lag1",
    "jumlah_transaksi_lag1",
    "jumlah_transaksi_lag7",
    "jumlah_transaksi_rata7",
    "total_berat_lag1",
    "total_berat_lag7",
    "total_berat_rata7",
    "jarak_ke_lebaran",
    "hari_0",
    "hari_1",
    "hari_2",
    "hari_3",
    "hari_4",
    "hari_5",
    "hari_6",
]


def hitung_metrik(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(root_mean_squared_error(y_true, y_pred))
    mape = float(np.mean(np.abs((y_true - y_pred) / np.where(y_true == 0, np.nan, y_true))) * 100)
    wape = float(np.sum(np.abs(y_true - y_pred)) / np.sum(np.abs(y_true)) * 100)
    r2 = float(r2_score(y_true, y_pred))
    return {
        "mae_gram": round(mae, 3),
        "rmse_gram": round(rmse, 3),
        "mape_persen": round(mape, 2),
        "wape_persen": round(wape, 2),
        "r2": round(r2, 4),
    }


def main() -> None:
    train = pd.read_csv(TRAIN_CSV, parse_dates=["tanggal"])
    test = pd.read_csv(TEST_CSV, parse_dates=["tanggal"])

    X_train, y_train = train[FITUR], train[TARGET]
    X_test, y_test = test[FITUR], test[TARGET]

    model = TransformedTargetRegressor(
        regressor=RandomForestRegressor(
            n_estimators=300,
            max_depth=6,
            min_samples_leaf=8,
            random_state=42,
            n_jobs=-1,
        ),
        func=np.log1p,
        inverse_func=np.expm1,
    )
    model.fit(X_train, y_train)

    y_pred = np.maximum(0.0, model.predict(X_test))
    metrik = hitung_metrik(y_test.values, y_pred)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    paket = {
        "model": model,
        "fitur": FITUR,
        "target": TARGET,
        "versi": "rf-log1p-v1",
        "nama_model": "RandomForestRegressor (log1p)",
        "metrik_test_2026": metrik,
        "dilatih": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    joblib.dump(paket, MODEL_PATH)
    print(f"Model disimpan ke: {MODEL_PATH}")
    print(f"Metrik Test 2026 : {metrik}")


if __name__ == "__main__":
    main()
