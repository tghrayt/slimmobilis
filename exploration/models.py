"""Modèles comparés et périodes de l'ADR 0008."""

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor

TRAIN_START = "2021-07-01"  # le premier semestre 2021 ne sert que d'historique
CALIBRATION_START = "2025-01-01"
TEST_START = "2025-07-01"
# Chaque période est prédite avec les seules ventes qui la précèdent.
FOLDS = [("2023-07-01", "2024-01-01"), ("2024-01-01", "2024-07-01"), ("2024-07-01", "2025-01-01")]
THREADS = 6


def lightgbm(quantile: float | None = None, **overrides) -> LGBMRegressor:
    objective = {"objective": "regression_l1"}
    if quantile is not None:
        objective = {"objective": "quantile", "alpha": quantile}
    params = {
        "n_estimators": 600, "learning_rate": 0.05, "num_leaves": 31,
        "subsample": 0.8, "subsample_freq": 1, "colsample_bytree": 0.8,
        "random_state": 0, "deterministic": True, "force_row_wise": True,
        "n_jobs": THREADS, "verbose": -1,
    }
    return LGBMRegressor(**(params | objective | overrides))


def catboost(quantile: float | None = None, **overrides) -> CatBoostRegressor:
    loss = "MAE" if quantile is None else f"Quantile:alpha={quantile}"
    params = {
        "iterations": 600, "learning_rate": 0.1, "depth": 6, "random_seed": 0,
        "thread_count": THREADS, "verbose": 0, "allow_writing_files": False,
    }
    return CatBoostRegressor(**(params | {"loss_function": loss} | overrides))


def predict_price(model, features: pd.DataFrame, level: pd.Series) -> pd.Series:
    """Le modèle prédit un écart au marché : on revient ici à un prix en euros."""
    ratio = pd.Series(np.exp(model.predict(features)), index=features.index)
    return ratio * level * features["surface"]
