"""Test final de l'ADR 0008, sur le second semestre 2025.

    python final_test.py --repetition   même calcul décalé d'un semestre, sans le jeu de test
    python final_test.py --final        test final, refusé si un résultat existe déjà
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

import baseline
from dvf_cleaning import clean_sales, load_raw
from features import training_set
from intervals import apply_margin, calibrate_margin, coverage
from models import CALIBRATION_START, TEST_START, TRAIN_START, lightgbm, predict_price

ROOT = Path(__file__).resolve().parent
RESULT = ROOT / "test_final.json"
FROZEN = ["dvf_cleaning.py", "features.py", "models.py", "intervals.py", "baseline.py",
          "dvf_manifest.json"]
MIN_GAIN_PCT = 20
COVERAGE_PCT = (75, 85)


def run(calibration_start: str, test_start: str, test_end: str) -> dict:
    sales = clean_sales(load_raw(ROOT / "data" / "raw")).sales
    sales = sales[sales["date"] < test_end]
    features, target, level = training_set(sales, TRAIN_START, test_end)
    info = sales.loc[features.index]
    train = info["date"] < calibration_start
    calibration = (info["date"] >= calibration_start) & (info["date"] < test_start)
    test = info["date"] >= test_start
    kinds, sold = info["type_local"], info[test]

    price = predict_price(
        lightgbm().fit(features[train], target[train]), features[test], level[test]
    )

    def bound(quantile: float) -> pd.Series:
        model = lightgbm(quantile=quantile).fit(features[train], target[train])
        return pd.Series(model.predict(features), index=features.index)

    low, high = bound(0.1), bound(0.9)
    margin = calibrate_margin(
        target[calibration], low[calibration], high[calibration], kinds[calibration], 0.8
    )
    low, high = apply_margin(low[test], high[test], kinds[test], margin)

    past = baseline.between(sales, pd.Timestamp(test_start) - pd.DateOffset(months=12), test_start)
    reference = baseline.predict_price(past, sold, ["section", "code_commune"], min_sales=5)

    results = {}
    for name in ["Ensemble", "Appartement", "Maison"]:
        chosen = (sold["type_local"] == name) | (name == "Ensemble")
        base = baseline.evaluate(sold["prix"][chosen], reference[chosen])
        model = baseline.evaluate(sold["prix"][chosen], price[chosen])
        cheap, dear = np.exp(low[chosen]), np.exp(high[chosen])
        results[name] = {
            "ventes": int(chosen.sum()),
            "baseline_erreur_pct": base["erreur_mediane_pct"],
            "modele_erreur_pct": model["erreur_mediane_pct"],
            "gain_pct": (1 - model["erreur_mediane_pct"] / base["erreur_mediane_pct"]) * 100,
            "a_10_pct": model["a_10_pct"],
            "a_20_pct": model["a_20_pct"],
            "biais_median_pct": model["biais_median_pct"],
            "couverture_pct": coverage(target[test][chosen], low[chosen], high[chosen]),
            "largeur_plus_ou_moins_pct": ((dear - cheap) / (dear + cheap) * 100).median(),
        }

    whole = results["Ensemble"]
    criteria = {
        "gain_d_au_moins_20_pct": whole["gain_pct"] >= MIN_GAIN_PCT,
        "meilleur_sur_appartements_et_maisons": all(
            results[k]["gain_pct"] > 0 for k in ("Appartement", "Maison")
        ),
        "couverture_entre_75_et_85_pct": COVERAGE_PCT[0] <= whole["couverture_pct"] <= COVERAGE_PCT[1],
    }
    return {
        "test": [test_start, test_end],
        "resultats": {k: {m: round(float(v), 2) for m, v in r.items()} for k, r in results.items()},
        "criteres": {k: bool(v) for k, v in criteria.items()},
        "reussi": all(criteria.values()),
        "empreintes": {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FROZEN},
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--repetition", action="store_true")
    mode.add_argument("--final", action="store_true")
    if parser.parse_args().repetition:
        report = run("2024-07-01", CALIBRATION_START, TEST_START)
    else:
        if RESULT.exists():
            raise SystemExit(f"Test final déjà exécuté : voir {RESULT.name}")
        report = run(CALIBRATION_START, TEST_START, "2026-01-01")
        RESULT.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    print(pd.DataFrame(report["resultats"]).to_string())
    print(json.dumps(report["criteres"], indent=1), "\nRéussi :", report["reussi"])


if __name__ == "__main__":
    main()
